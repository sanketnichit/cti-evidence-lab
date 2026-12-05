"""Publish only aggregate sensitivity counts from the frozen private Unit 42 pair."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.unit42_source_review import FORMS, rows, validate
from src.record_json import load_object

REQUIRED_FILES = {"original.zip", "packet.json", *FORMS}


def read_graph(directory, binding, post):
    checksums = binding["sha256"]
    if not REQUIRED_FILES.issubset(checksums):
        raise ValueError("The input binding does not cover the original ZIP and all return forms")
    for name in REQUIRED_FILES:
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != checksums[name]:
            raise ValueError(f"Reviewer input checksum differs for {name}")
    review = validate(directory)
    if review["reviewer_id"] != binding["reviewer_id"]:
        raise ValueError("Reviewer slot does not match its frozen input binding")
    if not any(row["post_id"] == post and row["completion"] == "COMPLETE"
               and row["prior_exposure"] in {"NONE", "SOURCE_SEEN"}
               and row["coverage"] == "CHAIN_ESTABLISHED" for row in review["posts"]):
        raise ValueError("The aligned post must be complete, eligible and assessable in both returns")
    actions = {f'{row["episode_id"]}/{row["action_id"]}': row["technique_id"]
               for row in rows(directory, "actions.csv", forms=FORMS) if row["post_id"] == post}
    edges = {(f'{row["episode_id"]}/{row["from_action"]}', f'{row["episode_id"]}/{row["to_action"]}')
             for row in rows(directory, "relations.csv", forms=FORMS)
             if row["post_id"] == post and row["decision"] == "BEFORE"}
    paths = {path for path in permutations(actions, 3)
             if (path[0], path[1]) in edges and (path[1], path[2]) in edges}
    return actions, paths


def omission_counts(matches, shared):
    histogram = Counter(sum(omitted not in path for path in shared) for omitted in range(matches))
    memberships = list(map(set, shared))
    smallest = []
    active = sorted(set().union(*memberships))
    for size in range(1, len(active) + 1):
        smallest = [removed for removed in combinations(active, size)
                    if all(members.intersection(removed) for members in memberships)]
        if smallest:
            break
    return {
        "shared_paths_remaining_after_one_pair_omission": {str(k): v for k, v in sorted(histogram.items())},
        "minimum_pairs_to_remove_all_shared_paths": len(smallest[0]) if smallest else 0,
        "number_of_minimum_removal_sets": len(smallest) if shared else 1,
    }


def analyze(alignment, directories):
    pairs = alignment["one_to_one"]
    bindings = alignment["inputs"]
    if len(bindings) != 2 or len({binding["reviewer_id"] for binding in bindings}) != 2:
        raise ValueError("Expected two different frozen reviewer inputs")
    if not pairs or any(len(pair) != 2 for pair in pairs):
        raise ValueError("Expected a nonempty one-to-one action alignment")
    paths, labels, scope = [], [], []
    for slot, (directory, binding) in enumerate(zip(directories, bindings, strict=True)):
        actions, submitted = read_graph(directory, binding, alignment["matched_post"])
        ids = {pair[slot]: i for i, pair in enumerate(pairs)}
        if len(ids) != len(pairs) or not ids.keys() <= actions.keys():
            raise ValueError("Each matched action must be present and used only once")
        aligned_paths = {tuple(ids[action] for action in path) for path in submitted
                         if all(action in ids for action in path)}
        paths.append(aligned_paths)
        labels.append({i: actions[action] for action, i in ids.items()})
        scope.append({"submitted_paths": len(submitted), "paths_in_alignment": len(aligned_paths),
                      "paths_outside_alignment": len(submitted) - len(aligned_paths)})
    shared = paths[0] & paths[1]
    known = compatible = one_sided = 0
    for path in shared:
        left, right = (tuple(side[action] for action in path) for side in labels)
        agrees = all(a == b or not a or not b for a, b in zip(left, right))
        known += all(left) and left == right
        compatible += agrees
        one_sided += agrees and (all(left) != all(right))
    return {
        "aligned_action_pairs": len(pairs),
        "returned_path_scope": scope,
        "shared_action_paths": len(shared),
        **omission_counts(len(pairs), shared),
        "shared_paths_with_matching_known_labels": known,
        "shared_paths_with_compatible_partial_labels": compatible,
        "shared_paths_with_compatible_labels_and_one_fully_mapped_return": one_sided,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alignment", type=Path, required=True)
    parser.add_argument("--expect-alignment-sha256", required=True)
    parser.add_argument("--returns", type=Path, nargs=2, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.alignment.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.expect_alignment_sha256:
        parser.error("The alignment does not match the expected frozen checksum")
    result = analyze(load_object(raw), args.returns)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
