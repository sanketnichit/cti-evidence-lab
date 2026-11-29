"""Build blank Unit 42 review packets and validate returned source judgments."""
from __future__ import annotations

import argparse
import json
import re
import sys
from itertools import permutations
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from examples.unit42_holdout import DIRECTORY
from scripts.build_reviewer_packets import csv_text
from scripts.incident_source_review import rows
from src.occurrence_queries import validate as validate_ordering

VERSION = "unit42-source-review-v0.2"
FORMS = {
    "reviews.csv": ["post_id", "completion", "prior_exposure", "coverage", "scope_locator", "notes"],
    "actions.csv": ["post_id", "episode_id", "action_id", "description", "outcome", "technique_id",
                    "locator", "rationale"],
    "relations.csv": ["post_id", "episode_id", "from_action", "to_action", "decision", "locator", "rationale"],
}
COVERAGE = {"NO_SEPARABLE_INCIDENT", "INCIDENT_BOUNDARY_UNCERTAIN", "NO_EXPLICIT_CHAIN", "CHAIN_ESTABLISHED"}


def packet(reviewer):
    if not re.fullmatch(r"R[0-9]{2,4}", reviewer):
        raise ValueError("Use a pseudonymous reviewer ID such as R01")
    frame = json.loads((DIRECTORY / "frame.json").read_bytes())
    items = {item["guid"]: item for item in frame["items"]}
    sources = [
        {"post_id": f"U{index}", "title": items[guid]["title"], "url": items[guid]["link"]}
        for index, guid in enumerate(frame["selected_guids"], 1)
    ]
    return {"version": VERSION, "reviewer_id": reviewer, "frame_sha256": frame["sha256"],
            "post_ids": [row["post_id"] for row in sources]}, sources


def build(output, reviewer):
    identity, sources = packet(reviewer)
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"unit42-source-review-{reviewer}.zip"
    with ZipFile(path, "x", ZIP_DEFLATED) as archive:
        archive.writestr("REVIEW_GUIDE.md", (DIRECTORY / "REVIEW_GUIDE.md").read_text(encoding="utf-8"))
        archive.writestr("packet.json", json.dumps(identity, indent=2) + "\n")
        archive.writestr("sources.csv", csv_text(["post_id", "title", "url"], sources))
        for name, fields in FORMS.items():
            initial = ({"post_id": post} for post in identity["post_ids"]) if name == "reviews.csv" else ()
            archive.writestr(name, csv_text(fields, initial))
    return path


def validate(directory):
    identity = json.loads((directory / "packet.json").read_bytes())
    if identity != packet(identity["reviewer_id"])[0]:
        raise ValueError("Unexpected reviewer packet or sampling frame")
    reviews = rows(directory, "reviews.csv", forms=FORMS)
    if [row["post_id"] for row in reviews] != identity["post_ids"]:
        raise ValueError("Supply one review per assigned post in packet order")
    by_post = {row["post_id"]: row for row in reviews}
    for row in reviews:
        complete = row["completion"] == "COMPLETE"
        if row["completion"] not in {"COMPLETE", "PARTIAL", "INACCESSIBLE"}:
            raise ValueError("Record the completion status of each post")
        if row["prior_exposure"] not in {"NONE", "SOURCE_SEEN", "INTERPRETATION_SEEN", "UNSURE"}:
            raise ValueError("Record prior exposure for every post")
        if row["coverage"] not in (COVERAGE if complete else {"UNASSESSED"}):
            raise ValueError("Partial or inaccessible posts must remain unassessed")
        if not row["notes"] or (complete and not row["scope_locator"]):
            raise ValueError("Record scope and evidence for each coverage decision")

    episodes = {}
    for row in rows(directory, "actions.csv", forms=FORMS):
        post, episode, action = (row[k] for k in ("post_id", "episode_id", "action_id"))
        if post not in by_post or by_post[post]["completion"] == "INACCESSIBLE" or not episode or not action:
            raise ValueError("Every action needs an accessible post, an episode and a local ID")
        actions = episodes.setdefault((post, episode), {})
        if action in actions or not all(row[k] for k in ("description", "locator", "rationale")):
            raise ValueError("Each action needs a unique ID and an evidence location")
        if row["outcome"] not in {"REPORTED", "SUCCEEDED", "ATTEMPTED", "UNCERTAIN"}:
            raise ValueError("Record each action's outcome")
        label = row["technique_id"]
        if label and not re.fullmatch(r"T[0-9]{4}", label):
            raise ValueError("Supply an ATT&CK parent identifier or leave the mapping empty")
        actions[action] = {label} if label else set()

    decisions = {episode: {} for episode in episodes}
    for row in rows(directory, "relations.csv", forms=FORMS):
        episode = row["post_id"], row["episode_id"]
        edge = row["from_action"], row["to_action"]
        a, b = edge
        actions = episodes.get(episode, {})
        if a == b or a not in actions or b not in actions or edge in decisions[episode]:
            raise ValueError("Relations need distinct, unique endpoints in the same episode")
        if row["decision"] not in {"BEFORE", "UNCERTAIN", "EXCLUDE"} or not row["locator"] or not row["rationale"]:
            raise ValueError("Record each relation decision and its evidence")
        decisions[episode][edge] = row["decision"]

    path_counts = dict.fromkeys(by_post, 0)
    for episode, actions in episodes.items():
        before = {edge for edge, decision in decisions[episode].items() if decision == "BEFORE"}
        validate_ordering(actions, before)
        path_counts[episode[0]] += sum((a, b) in before and (b, c) in before
                                       for a, b, c in permutations(actions, 3))
    for post, row in by_post.items():
        if row["completion"] == "COMPLETE" and bool(path_counts[post]) != (row["coverage"] == "CHAIN_ESTABLISHED"):
            raise ValueError(f"Coverage decision and retained ordering disagree for {post}")
    return {"status": "STRUCTURE_CHECKED", "reviewer_id": identity["reviewer_id"],
            "posts": [{"post_id": row["post_id"], "completion": row["completion"],
                       "prior_exposure": row["prior_exposure"], "coverage": row["coverage"],
                       "submitted_paths": path_counts[row["post_id"]]} for row in reviews]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", type=Path)
    mode.add_argument("--validate", type=Path)
    parser.add_argument("--reviewer")
    args = parser.parse_args()
    if args.build:
        if not args.reviewer:
            parser.error("--build requires --reviewer")
        print(build(args.build, args.reviewer).name)
    else:
        print(json.dumps(validate(args.validate), indent=2))


if __name__ == "__main__":
    main()
