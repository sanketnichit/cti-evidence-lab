"""Recompute the query results for the scoped Unit 42 holdout reading."""
from __future__ import annotations

import json
from pathlib import Path

from examples.profile_uncertainty import compare
from src.occurrence_queries import evaluate_with_coverage

DIRECTORY = Path(__file__).resolve().parents[1] / "research/experiments/unit42_holdout_v0.2"


def run():
    frame = json.loads((DIRECTORY / "frame.json").read_bytes())
    assessment = json.loads((DIRECTORY / "assessment.json").read_bytes())
    if [row["guid"] for row in assessment["posts"]] != frame["selected_guids"]:
        raise ValueError("The assessment does not cover the selected posts in frame order")

    case = assessment["scoped_case"]
    mappings = {action: set(labels) for action, labels in case["mappings"].items()}
    edges = {tuple(pair) for pair in case["before"]}
    withheld = {**mappings, case["alternative_withholds"]: set()}
    vocabulary = sorted(set().union(*mappings.values()))
    return {
        "post_coverage": {row["guid"]: row["status"] for row in assessment["posts"]},
        "declared_vocabulary": vocabulary,
        "episode": evaluate_with_coverage(mappings, edges),
        "mapping_sensitivity": compare([(mappings, edges), (withheld, edges)], vocabulary),
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
