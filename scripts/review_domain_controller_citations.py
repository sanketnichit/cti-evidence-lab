"""Generate a blank citation review packet and replay a completed review."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from examples.domain_controller_citation_roles import SUPPORT, run
from scripts.audit_rdp_case import verify
from scripts.investigate_sequence import load_case
from src.record_json import load_object

GUIDE = """# Review of ordering citations

Extract the packet and open review.html in a browser. Complete each row and
download your review. The form saves a JSON file on your device. The blank
review.json is available if you prefer to fill the form by hand.

Open the publisher report linked in the form. Paragraph numbers count nonempty
HTML paragraphs from the start of the saved report, including the introductory
paragraphs. The case record uses collapsed whitespace and excludes captions
that are outside HTML paragraphs. Use nearby text to locate each passage.

Assess each proposed ordering using the two stated actions. For each row, list
every smallest-by-inclusion group of listed evidence IDs that establishes the
order. A group can contain one passage, or several passages when they are
jointly necessary. For example, use [["X1"], ["X2", "X3"]] if X1 alone suffices
and X2 plus X3 suffice together. Use [] if no listed set establishes the order.
Leave null if you cannot decide. Explain your reading and flag any uncertainty
about whether the passages describe the stated actions. Keep the form fields
and case identifiers intact. Fill only prior_exposure, support_sets and rationale.

Record prior_exposure as YES, NO or UNSURE based on whether you have seen the
project's answers for these citations. Work through the packet before opening
the project analysis. Return the completed JSON and, if available, the HTML
snapshot you used. Use only your assigned reviewer ID in the form.
"""


def form(case, reviewer):
    if not re.fullmatch(r"R[0-9]{2,4}", reviewer):
        raise ValueError("Use a pseudonymous reviewer ID such as R01")
    actions = {row["event_id"]: row["description"] for row in case["occurrences"]}
    paragraphs = {row["evidence_id"]: row["paragraph_number"] for row in case["evidence"]}
    return {
        "protocol": "domain-controller-citations-v1",
        "reviewer": reviewer,
        "source": case["source"]["url"],
        "paragraph_text_sha256": case["source"]["paragraph_text_sha256"],
        "prior_exposure": None,
        "rows": [{
            "id": row["relation_id"],
            "earlier_action": actions[row["source_event"]],
            "later_action": actions[row["target_event"]],
            "candidates": {e: paragraphs[e] for e in row["evidence_ids"]},
            "support_sets": None,
            "rationale": "",
        } for row in case["relations"]],
    }


def write_packet(path, case, reviewer):
    blank = json.dumps(form(case, reviewer), indent=2) + "\n"
    template = (ROOT / "web/citation_review.html").read_text(encoding="utf-8")
    page = template.replace("__REVIEW_PACKET__", blank.replace("<", r"\u003c"))
    with ZipFile(path, "x", ZIP_DEFLATED) as packet:
        packet.writestr("REVIEW_GUIDE.md", GUIDE)
        packet.writestr("review.html", page)
        packet.writestr("review.json", blank)


def read_review(case, raw):
    submitted = load_object(raw)
    reviewer = submitted.get("reviewer")
    if not isinstance(reviewer, str):
        raise ValueError("Use the assigned reviewer ID")
    expected = form(case, reviewer)
    fields = {"support_sets", "rationale"}
    if not isinstance(submitted.get("rows"), list) or any(
        not isinstance(row, dict) or not fields <= row.keys() for row in submitted["rows"]
    ):
        raise ValueError("Each citation row needs support_sets and rationale")
    fixed_rows = [{k: v for k, v in row.items() if k not in fields} for row in submitted["rows"]]
    expected_rows = [{k: v for k, v in row.items() if k not in fields} for row in expected["rows"]]
    if (fixed_rows != expected_rows or
            {k: v for k, v in expected.items() if k not in {"rows", "prior_exposure"}} !=
            {k: v for k, v in submitted.items() if k not in {"rows", "prior_exposure"}}):
        raise ValueError("The return does not match the issued case form")
    if submitted.get("prior_exposure") not in ("YES", "NO", "UNSURE"):
        raise ValueError("Record prior exposure as YES, NO or UNSURE")
    support = {}
    for row in submitted["rows"]:
        groups = row["support_sets"]
        if groups is not None and (not isinstance(groups, list) or any(
            not isinstance(group, list) or not group or any(
                not isinstance(e, str) or e not in row["candidates"] for e in group
            ) or len(group) != len(set(group)) for group in groups
        )):
            raise ValueError(f"Invalid evidence groups for {row['id']}")
        if groups is not None:
            sets = [set(group) for group in groups]
            if any(left <= right for i, left in enumerate(sets) for j, right in enumerate(sets) if i != j):
                raise ValueError(f"Remove duplicate or redundant groups for {row['id']}")
        if not isinstance(row["rationale"], str) or not row["rationale"].strip():
            raise ValueError(f"Explain the judgment for {row['id']}")
        support[row["id"]] = groups
    return submitted, support


def evidence_groups(groups):
    return {frozenset(group) for group in groups}


def query_cut_bounds(submitted, support):
    """Vary only unknown rows within the evidence candidates on the issued form."""
    lower = {row: groups if groups is not None else [] for row, groups in support.items()}
    upper = {
        row["id"]: (support[row["id"]] if support[row["id"]] is not None
                    else [[candidate] for candidate in row["candidates"]])
        for row in submitted["rows"]
    }
    result = []
    for low, high in zip(run(lower), run(upper), strict=True):
        first = len(low["minimum_withdrawals"][0])
        last = len(high["minimum_withdrawals"][0])
        if low["profile"] != high["profile"] or low["query"] != high["query"] or first > last:
            raise AssertionError("Citation bounds do not match the declared query or ordering")
        support_across_completions = "ALL" if first else "SOME" if last else "NONE"
        result.append({
            "profile": low["profile"],
            "query": low["query"],
            "completions_with_known_witness": support_across_completions,
            "minimum_withdrawal_size_lower": first,
            "minimum_withdrawal_size_upper": last,
        })
    return {
        "lower_assumption": "Unknown rows have no sufficient group.",
        "upper_assumption": "Each listed candidate is individually sufficient on an unknown row.",
        "queries": result,
    }


def review_result(submitted, support, raw, source_html, case):
    complete = all(groups is not None for groups in support.values())
    return {
        "reviewer": submitted["reviewer"],
        "prior_exposure": submitted["prior_exposure"],
        "return_sha256": hashlib.sha256(raw).hexdigest(),
        "snapshot_check": verify(source_html.read_bytes(), case) if source_html else None,
        "matching_rows": [row for row, groups in support.items() if groups is not None and
                          evidence_groups(groups) == evidence_groups(SUPPORT[row])],
        "unknown_rows": [row for row, groups in support.items() if groups is None],
        "unsupported_rows": [row for row, groups in support.items() if groups == []],
        "query_cuts": run(support) if complete else None,
        "query_cut_bounds": None if complete else query_cut_bounds(submitted, support),
    }


def analyze(case, raw, source_html):
    submitted, support = read_review(case, raw)
    return review_result(submitted, support, raw, source_html, case)


def compare_reviews(case, left, right, *, left_source=None, right_source=None):
    submitted_left, support_left = read_review(case, left)
    submitted_right, support_right = read_review(case, right)
    if submitted_left["reviewer"] == submitted_right["reviewer"]:
        raise ValueError("Use returns from two distinct reviewer IDs")
    rows = []
    for row, first in support_left.items():
        second = support_right[row]
        both_assessed = first is not None and second is not None
        rows.append({
            "row": row,
            "left_status": citation_status(first),
            "right_status": citation_status(second),
            "exact_agreement": evidence_groups(first) == evidence_groups(second) if both_assessed else None,
        })
    comparisons = [
        review_result(submitted_left, support_left, left, left_source, case),
        review_result(submitted_right, support_right, right, right_source, case),
    ]
    if any(result["query_cuts"] is not None for result in comparisons):
        baseline = run()
        for result in comparisons:
            cuts = result["query_cuts"]
            if cuts is not None:
                result["changed_query_cuts"] = [
                    {"profile": actual["profile"], "query": actual["query"],
                     "recorded": expected["minimum_withdrawals"],
                     "reviewed": actual["minimum_withdrawals"]}
                    for expected, actual in zip(baseline, cuts, strict=True) if expected != actual
                ]
    return {
        "method": "domain-controller-citations-comparison-v1",
        "rows_compared": len(rows),
        "both_assessed_rows": sum(row["exact_agreement"] is not None for row in rows),
        "exact_agreement_rows": sum(row["exact_agreement"] is True for row in rows),
        "rows": rows,
        "left": comparisons[0],
        "right": comparisons[1],
    }


def citation_status(groups):
    if groups is None:
        return "UNKNOWN"
    return "SUPPORTED" if groups else "UNSUPPORTED"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reviewer")
    mode.add_argument("--return-form", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-html", type=Path)
    parser.add_argument("--compare-with", type=Path, help="Second reviewer return for paired analysis")
    parser.add_argument("--second-source-html", type=Path)
    args = parser.parse_args()
    if (args.compare_with and not args.return_form) or (args.second_source_html and not args.compare_with):
        parser.error("--compare-with requires --return-form and --second-source-html requires --compare-with")
    case = load_case("domain-controller")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.reviewer:
        write_packet(args.output, case, args.reviewer)
    else:
        raw = args.return_form.read_bytes()
        if args.compare_with:
            result = compare_reviews(case, raw, args.compare_with.read_bytes(),
                                     left_source=args.source_html, right_source=args.second_source_html)
        else:
            result = analyze(case, raw, args.source_html)
        with args.output.open("x", encoding="utf-8") as file:
            file.write(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
