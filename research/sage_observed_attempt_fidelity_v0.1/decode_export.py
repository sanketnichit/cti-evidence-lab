"""Decode attempt blocks from the original DOT of the pinned SAGE writer."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re

from verify_attempts import ordered_blocks, parse_dot


def decode(path: Path) -> dict:
    # The displayed victim is exported in the objective root. The decoder accepts
    # only the native writer's original statement order and has no reference input.
    text = path.read_text(encoding="utf-8")
    victims = set(re.findall(r'^"Victim: ([^"\n]+)\n[^"]+" \[shape=doubleoctagon', text, re.M))
    if len(victims) != 1:
        raise ValueError("Expected one SAGE victim summary root")
    victim = victims.pop()
    edges, objectives, _ = parse_dot(path, victim)
    blocks = ordered_blocks(edges, objectives)
    if not blocks:
        raise ValueError("The export does not supply complete ordered attempt blocks")
    return {"victim": victim, "attempts": [
        [asdict(edges[i]) for i in block] for block in blocks
    ]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_dot", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(decode(args.original_dot), indent=2))
    except ValueError as exc:
        parser.exit(2, f"Unresolved: {exc}\n")
