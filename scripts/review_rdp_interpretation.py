"""Build blank source-review packets and replay RDP judgments separately."""

import argparse
import json
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from examples.profile_uncertainty import STATUSES, reference_ranks
from scripts.audit_rdp_case import digest, verify
from scripts.investigate_sequence import load_case
from src.occurrence_queries import validate
from src.record_json import load_object

GUIDE = ROOT / "research/case_studies/dfir_rdp_sequence_v0.2/REVIEW_GUIDE.md"
QUERIES = (("T1021", "T1021", "T1070"), ("T1021", "T1070", "T1021"),
           ("T1070", "T1021", "T1070"))
ACTIONS = (
    ("rdp_attempt_1", "Earlier alleged remote-access attempt"),
    ("rdp_attempt_2", "Later alleged remote-access attempt"),
    ("account_removal_1", "Temporary-account removal associated with the earlier attempt"),
    ("account_removal_2", "Temporary-account removal associated with the later attempt"),
)
ACTION_IDS = {node: f"A{i}" for i, (node, _) in enumerate(ACTIONS, 1)}


def form(case, reviewer):
    if not re.fullmatch(r"R[0-9]{2,4}", reviewer):
        raise ValueError("Use a pseudonymous reviewer ID such as R01")
    pairs = [(ACTION_IDS[row["source_event"]], ACTION_IDS[row["target_event"]])
             for row in case["relations"]]
    return {
        "protocol": "rdp-interpretation-v1",
        "reviewer": reviewer,
        "source": case["source"]["url"],
        "prior_exposure": None,
        "actions": [{"id": ACTION_IDS[node], "prompt": text, "decision": None, "parent_technique": None,
                     "locator": "", "rationale": ""} for node, text in ACTIONS],
        "ordering": [{"id": f"O{i}", "first": first, "second": second, "decision": None,
                      "locator": "", "rationale": ""} for i, (first, second) in enumerate(pairs, 1)],
    }


def write_packet(path, case, reviewer):
    blank = form(case, reviewer)
    with ZipFile(path, "x", ZIP_DEFLATED) as packet:
        packet.writestr("REVIEW_GUIDE.md", GUIDE.read_bytes())
        packet.writestr("review.json", json.dumps(blank, indent=2) + "\n")


def read_review(case, raw):
    review = load_object(raw)
    reviewer = review.get("reviewer")
    if not isinstance(reviewer, str):
        raise ValueError("The review needs a pseudonymous reviewer ID")
    expected = form(case, reviewer)
    if review.keys() != expected.keys() or any(review[key] != expected[key] for key in ("protocol", "source")):
        raise ValueError("Unexpected review protocol or source")
    if review["prior_exposure"] not in ("YES", "NO", "UNSURE"):
        raise ValueError("Record prior exposure as YES, NO or UNSURE")
    for section, choices in (("actions", ("REPORTED", "NOT_ESTABLISHED", "UNCERTAIN")),
                             ("ordering", ("BEFORE", "AFTER", "NOT_ESTABLISHED", "UNCERTAIN"))):
        submitted = review[section]
        if not isinstance(submitted, list) or len(submitted) != len(expected[section]):
            raise ValueError(f"Keep all {section} rows in the packet")
        for row, blank in zip(submitted, expected[section]):
            if (not isinstance(row, dict) or row.keys() != blank.keys()
                    or any(row[key] != blank[key] for key in ("id", "prompt", "first", "second") if key in blank)):
                raise ValueError(f"Keep the {section} identifiers and prompts unchanged")
            if row["decision"] not in (*choices, None):
                raise ValueError(f"Invalid decision for {row['id']}")
            if (not all(isinstance(row[key], str) for key in ("locator", "rationale"))
                    or row["decision"] is not None and not row["rationale"].strip()
                    or row["decision"] in ("REPORTED", "BEFORE", "AFTER") and not row["locator"].strip()):
                raise ValueError(f"Record rationale for decisions and a locator for accepted facts in {row['id']}")
            label = row.get("parent_technique")
            if label is not None and (row["decision"] != "REPORTED" or not isinstance(label, str)
                                      or not re.fullmatch(r"T[0-9]{4}", label)):
                raise ValueError(f"Use a parent technique ID only for a reported action in {row['id']}")
    return review


def analyze(case, raw, source_html=None):
    review = read_review(case, raw)
    mappings = {row["id"]: {row["parent_technique"]} if row["parent_technique"] else set()
                for row in review["actions"] if row["decision"] == "REPORTED"}
    edges = {(row["first"], row["second"]) if row["decision"] == "BEFORE" else (row["second"], row["first"])
             for row in review["ordering"] if row["decision"] in ("BEFORE", "AFTER")}
    validate(mappings, edges)
    unassessed = [row["id"] for section in ("actions", "ordering") for row in review[section]
                  if row["decision"] in (None, "UNCERTAIN")]
    ranks = reference_ranks((mappings, edges), QUERIES) if not unassessed else {}
    return review, {
        "reviewer": review["reviewer"],
        "prior_exposure": review["prior_exposure"],
        "input_sha256": digest(raw),
        "snapshot": verify(source_html.read_bytes(), case) if source_html else None,
        "unassessed_occurrence_or_ordering_rows": unassessed,
        "query_replay": [{"query": list(query), "status": STATUSES[rank]} for query, rank in ranks.items()],
    }


def compare(left, right):
    if left["reviewer"] == right["reviewer"]:
        raise ValueError("Use distinct reviewer IDs")
    result = {}
    for section in ("actions", "ordering"):
        assessed = [(a, b) for a, b in zip(left[section], right[section])
                    if a["decision"] not in (None, "UNCERTAIN") and b["decision"] not in (None, "UNCERTAIN")]
        result[section] = {"both_assessed": len(assessed),
                           "exact_decision_agreement": sum(a["decision"] == b["decision"] for a, b in assessed)}
    mapped = [(a, b) for a, b in zip(left["actions"], right["actions"])
              if a["decision"] == b["decision"] == "REPORTED"]
    result["mapping"] = {
        "both_reported": len(mapped),
        "same_known_label": sum(a["parent_technique"] is not None and a["parent_technique"] == b["parent_technique"]
                                for a, b in mapped),
        "both_unresolved": sum(a["parent_technique"] is None and b["parent_technique"] is None for a, b in mapped),
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reviewer")
    mode.add_argument("--return-form", type=Path)
    parser.add_argument("--source-html", type=Path)
    parser.add_argument("--compare-with", type=Path)
    parser.add_argument("--second-source-html", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if (not args.return_form and (args.source_html or args.compare_with or args.second_source_html)
            or args.second_source_html and not args.compare_with):
        parser.error("Snapshot and comparison options require the corresponding reviewer returns")
    case = load_case("rdp")
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.reviewer:
            write_packet(args.output, case, args.reviewer)
        else:
            left, analysis = analyze(case, args.return_form.read_bytes(), args.source_html)
            if args.compare_with:
                right, other = analyze(case, args.compare_with.read_bytes(), args.second_source_html)
                analysis = {"reviews": [analysis, other], "descriptive_comparison": compare(left, right)}
            with args.output.open("x", encoding="utf-8") as file:
                json.dump(analysis, file, indent=2)
                file.write("\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"RDP review failed: {error}\n")


if __name__ == "__main__":
    main()
