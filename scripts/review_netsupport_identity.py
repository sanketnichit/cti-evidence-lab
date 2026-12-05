"""Prepare a blinded review of the three facts behind the NetSupport sequence."""

import argparse
import json
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_rdp_case import digest, verify
from scripts.investigate_sequence import load_case
from src.record_json import load_object

GUIDE = ROOT / "research/experiments/incident_holdout_v0.1/NETSUPPORT_REVIEW_GUIDE.md"
PROMPTS = {
    "O1": "Order of the firewall change relative to the first description of remote execution.",
    "I1": "Whether the first description of remote execution and the specific payload run describe one action.",
    "O2": "Order of the specific payload run relative to creation of the scheduled task.",
}
CHOICES = {
    "O1": ("BEFORE", "AFTER", "NOT_ESTABLISHED", "UNCERTAIN"),
    "I1": ("SAME", "DISTINCT", "NOT_ESTABLISHED", "UNCERTAIN"),
    "O2": ("BEFORE", "AFTER", "NOT_ESTABLISHED", "UNCERTAIN"),
}
REQUIRED = {"O1": "BEFORE", "I1": "SAME", "O2": "BEFORE"}


def form(case, reviewer):
    if not re.fullmatch(r"R[0-9]{2,4}", reviewer):
        raise ValueError("Use a pseudonymous reviewer ID such as R01")
    return {
        "protocol": "netsupport-source-identity-v1",
        "reviewer": reviewer,
        "source": case["source"]["url"],
        "prior_exposure": None,
        "judgments": [{"id": row_id, "prompt": prompt, "decision": None, "locator": "", "rationale": ""}
                      for row_id, prompt in PROMPTS.items()],
    }


def write_packet(path, case, reviewer):
    blank = json.dumps(form(case, reviewer), indent=2) + "\n"
    guide = GUIDE.read_bytes()
    with ZipFile(path, "x", ZIP_DEFLATED) as packet:
        packet.writestr("REVIEW_GUIDE.md", guide)
        packet.writestr("review.json", blank)


def analyze(case, raw, source_html=None):
    review = load_object(raw)
    reviewer = review.get("reviewer")
    if not isinstance(reviewer, str):
        raise ValueError("The review needs a pseudonymous reviewer ID")
    expected = form(case, reviewer)
    if review.keys() != expected.keys() or any(review[k] != expected[k] for k in ("protocol", "source")):
        raise ValueError("Unexpected protocol or source")
    if review["prior_exposure"] not in ("YES", "NO", "UNSURE"):
        raise ValueError("Record prior exposure as YES, NO or UNSURE")
    rows = review["judgments"]
    if not isinstance(rows, list) or len(rows) != len(expected["judgments"]):
        raise ValueError("Keep all judgment rows")
    decisions = {}
    for row, blank in zip(rows, expected["judgments"]):
        if not isinstance(row, dict) or row.keys() != blank.keys() or any(row[k] != blank[k] for k in ("id", "prompt")):
            raise ValueError("Preserve judgment identifiers, prompts and order")
        row_id, answer = row["id"], row["decision"]
        if answer not in (*CHOICES[row_id], None):
            raise ValueError(f"Invalid decision for {row_id}")
        if (not all(isinstance(row[k], str) for k in ("locator", "rationale"))
                or answer is not None and not row["rationale"].strip()
                or answer in ("BEFORE", "AFTER", "SAME", "DISTINCT") and not row["locator"].strip()):
            raise ValueError(f"Provide the rationale and a locator for positive judgments in {row_id}")
        decisions[row_id] = answer
    unassessed = [row for row, decision in decisions.items() if decision in (None, "UNCERTAIN")]
    rejected = [row for row, decision in decisions.items() if row not in unassessed and decision != REQUIRED[row]]
    status = "NOT_ESTABLISHED" if rejected else "UNASSESSED" if unassessed else "SUPPORTED"
    return {
        "reviewer": reviewer,
        "prior_exposure": review["prior_exposure"],
        "input_sha256": digest(raw),
        "snapshot": verify(source_html.read_bytes(), case) if source_html else None,
        "decisions": decisions,
        "unassessed_rows": unassessed,
        "missing_required_facts": rejected,
        "scoped_sequence_status": status,
    }


def compare(left, right):
    if left["reviewer"] == right["reviewer"]:
        raise ValueError("Use distinct reviewer IDs")
    comparable = [key for key in PROMPTS if key not in left["unassessed_rows"] and key not in right["unassessed_rows"]]
    return {
        "reviews": [left, right],
        "both_assessed": comparable,
        "exact_agreement": [key for key in comparable if left["decisions"][key] == right["decisions"][key]],
    }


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
    case = load_case("dfir-netsupport")
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.reviewer:
            write_packet(args.output, case, args.reviewer)
        else:
            result = analyze(case, args.return_form.read_bytes(), args.source_html)
            if args.compare_with:
                result = compare(result, analyze(case, args.compare_with.read_bytes(), args.second_source_html))
            with args.output.open("x", encoding="utf-8") as file:
                file.write(json.dumps(result, indent=2) + "\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"NetSupport review failed: {error}\n")


if __name__ == "__main__":
    main()
