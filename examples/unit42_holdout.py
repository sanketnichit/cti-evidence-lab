"""Recompute the query results for the scoped Unit 42 holdout reading."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

from examples.profile_uncertainty import compare
from src.occurrence_queries import evaluate_with_coverage

DIRECTORY = Path(__file__).resolve().parents[1] / "research/experiments/unit42_holdout_v0.2"


def records():
    frame = json.loads((DIRECTORY / "frame.json").read_bytes())
    assessment = json.loads((DIRECTORY / "assessment.json").read_bytes())
    if [row["guid"] for row in assessment["posts"]] != frame["selected_guids"]:
        raise ValueError("The assessment does not cover the selected posts in frame order")
    return frame, assessment


def select_posts(items):
    if len(items) < 4 or len({item["guid"] for item in items}) != len(items):
        raise ValueError("The feed frame needs at least four items and unique GUIDs")
    dated = []
    for item in items:
        published = datetime.fromisoformat(item["published_utc"])
        if published.utcoffset() is None or not all(item[field].strip() for field in ("guid", "title", "link")):
            raise ValueError("Every feed item needs a GUID, title, link and timezone-aware publication date")
        dated.append((published, item["guid"]))
    # Sort by time descending and by GUID ascending within a timestamp.
    dated.sort(key=lambda row: row[1])
    dated.sort(key=lambda row: row[0], reverse=True)
    return [guid for _, guid in dated[:4]]


def parse_feed(raw):
    channel = ElementTree.fromstring(raw).find("channel")
    if channel is None:
        raise ValueError("The saved RSS feed has no channel")
    items = []
    for row in channel.findall("item"):
        date = parsedate_to_datetime(row.findtext("pubDate", "").strip())
        if date.utcoffset() is None:
            raise ValueError("An RSS item has no publication timezone")
        items.append({
            "guid": row.findtext("guid", "").strip(),
            "title": row.findtext("title", "").strip(),
            "link": row.findtext("link", "").strip(),
            "published_utc": date.astimezone(timezone.utc).isoformat(),
        })
    return items


def verify_sha256(path, expected):
    with path.open("rb") as file:
        actual = hashlib.file_digest(file, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Saved {path.name} differs from the recorded Unit 42 snapshot")


def source_audit(source_dir=None):
    frame, assessment = records()
    items = frame["items"]
    selected = select_posts(items)
    if selected != frame["selected_guids"]:
        raise ValueError("Recorded Unit 42 selection differs from the frozen sampling rule")
    if assessment["scoped_case"]["guid"] not in selected:
        raise ValueError("The assessed episode is outside the frozen sample")
    if source_dir is not None:
        raw = (source_dir / "feed.xml").read_bytes()
        if hashlib.sha256(raw).hexdigest() != frame["sha256"]:
            raise ValueError("Saved feed.xml differs from the recorded Unit 42 snapshot")
        observed = parse_feed(raw)
        if select_posts(observed) != selected or {item["guid"]: item for item in observed} != {
            item["guid"]: item for item in items
        }:
            raise ValueError("The saved Unit 42 feed does not reproduce the recorded metadata and selection")
        links = {row["guid"]: row["link"] for row in items}
        for row in assessment["posts"]:
            slug = urlsplit(links[row["guid"]]).path.rstrip("/").rsplit("/", 1)[-1]
            if not re.fullmatch(r"[a-z0-9-]+", slug):
                raise ValueError("Unexpected Unit 42 article slug")
            verify_sha256(source_dir / f"{slug}.html", row["sha256"])
    return {
        "mode": "LOCAL_FEED_AND_HTML_RECHECKED" if source_dir is not None else "RECORDED_FRAME_ONLY",
        "feed_sha256": frame["sha256"],
        "frame_items": len(items),
        "selected_guids": selected,
        "article_snapshots_checked": len(selected) if source_dir is not None else 0,
    }


def run():
    _, assessment = records()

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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-sources", type=Path, metavar="DIRECTORY",
                        help="Check the saved feed.xml and four article snapshots")
    args = parser.parse_args()
    print(json.dumps(source_audit(args.verify_sources) if args.verify_sources else run(), sort_keys=True, indent=2))
