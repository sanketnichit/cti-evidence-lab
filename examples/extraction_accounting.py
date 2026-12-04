"""Account for extraction claims and report outcomes without running a model."""

import argparse
import json
from collections import Counter
from pathlib import Path

from src.record_json import load_object

CLAIMS = {"actions": "actions", "mappings": "mappings", "before": "relations"}
OTHER_OUTCOMES = ("abstained", "rejected", "timeout", "reference_unavailable")


def summarize(reports, frozen_report_ids):
    """Summarize one frozen report set for a single extraction condition."""
    if not isinstance(frozen_report_ids, list) or not frozen_report_ids or any(
        not isinstance(report_id, str) or not report_id.strip() for report_id in frozen_report_ids
    ):
        raise ValueError("Supply a nonempty list of frozen report IDs")
    frozen = set(frozen_report_ids)
    if len(frozen) != len(frozen_report_ids) or not isinstance(reports, list):
        raise ValueError("The frozen report list needs unique IDs and a separate outcome list")
    outcomes = Counter(dict.fromkeys(("scored", *OTHER_OUTCOMES), 0))
    totals = {kind: Counter(dict.fromkeys(("submitted", "retained", "matched", "reference"), 0))
              for kind in CLAIMS}
    seen = set()
    for report in reports:
        if not isinstance(report, dict):
            raise ValueError("Every report outcome must be an object")
        report_id = report.get("report_id")
        outcome = report.get("outcome")
        if not isinstance(report_id, str) or not report_id.strip() or report_id in seen:
            raise ValueError("Every report needs a distinct nonempty report ID")
        if not isinstance(outcome, str) or outcome not in outcomes:
            raise ValueError(f"Unknown outcome for {report_id}")
        seen.add(report_id)
        outcomes[outcome] += 1
        if outcome != "scored":
            if "evaluation" in report:
                raise ValueError(f"Unscored report has an evaluation: {report_id}")
            continue
        evaluation = report["evaluation"]
        validation = evaluation["prediction_validation"]
        for kind, prefix in CLAIMS.items():
            score = evaluation["scores"][kind]
            counts = {
                "submitted": validation[f"{prefix}_submitted"],
                "retained": validation[f"{prefix}_retained"],
                "matched": score["matched"],
                "reference": score["reference"],
            }
            if (any(type(n) is not int or n < 0 for n in counts.values()) or
                    counts["matched"] > min(counts["retained"], counts["reference"]) or
                    counts["retained"] > counts["submitted"] or counts["retained"] != score["predicted"]):
                raise ValueError(f"Inconsistent {kind} accounting for {report_id}")
            totals[kind].update(counts)

    if seen != frozen:
        raise ValueError(f"Report outcomes do not cover the frozen set. "
                         f"Missing: {sorted(frozen - seen)}. Unexpected: {sorted(seen - frozen)}.")
    return {
        "reports": len(reports),
        "report_outcomes": dict(outcomes),
        "scored_report_fraction": outcomes["scored"] / len(reports),
        "claims_on_scored_reports": {
            kind: {
                **counts,
                "unretained": counts["submitted"] - counts["retained"],
                "retained_per_submitted": ratio(counts["retained"], counts["submitted"]),
                "matched_per_retained": ratio(counts["matched"], counts["retained"]),
                "matched_per_submitted": ratio(counts["matched"], counts["submitted"]),
                "matched_per_reference": ratio(counts["matched"], counts["reference"]),
            }
            for kind, counts in totals.items()
        },
    }


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcomes", type=Path, help="JSON object with a reports list for one frozen condition")
    args = parser.parse_args()
    data = load_object(args.outcomes.read_bytes())
    result = summarize(data["reports"], data["frozen_report_ids"])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
