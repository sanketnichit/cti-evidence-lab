"""Cross action identity and profile separation on the same known-label queries."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product
from pathlib import Path

from examples.profile_coherence import ROOT, witness_masks
from scripts.compare_sequence_profiles import GROUPS, comparison_context
from src.occurrence_queries import technique_answers

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/representation_comparison_results.json"


def projected_answers(mappings, edges):
    # Retain same-technique edges so that dropping action IDs cannot remove answers.
    return technique_answers({(left, right)
                              for first, second in edges
                              for left, right in product(mappings[first], mappings[second])})


def compare(graphs):
    pooled_mappings = defaultdict(set)
    pooled_edges = set()
    separate_projection = set()
    for mappings, edges in graphs:
        separate_projection.update(projected_answers(mappings, edges))
        pooled_edges.update(edges)
        for action, labels in mappings.items():
            pooled_mappings[action].update(labels)

    masks = witness_masks(graphs)
    coherent = {query for (_, query), mask in masks.items() if mask}
    pooled_occurrences = {query for _, query in masks}
    pooled_projection = projected_answers(pooled_mappings, pooled_edges)
    if not (coherent <= separate_projection <= pooled_projection
            and coherent <= pooled_occurrences <= pooled_projection):
        raise AssertionError("Relaxing either constraint must preserve known answers")
    return {
        "coherent": coherent,
        "projection_only": separate_projection - pooled_occurrences,
        "pooling_only": pooled_occurrences - separate_projection,
        "either_relaxation": (separate_projection & pooled_occurrences) - coherent,
        "both_required": pooled_projection - (separate_projection | pooled_occurrences),
    }


def finite_comparison():
    def joined(mask):
        return mask & 3 == 3 or mask & 12 == 12

    def projected(mask):
        return bool(mask & 5 and mask & 10)

    mappings = {"u": {"A"}, "v": {"B"}, "w": {"B"}, "x": {"C"}}
    edges = (("u", "v"), ("v", "x"), ("u", "w"), ("w", "x"))
    subsets = [{edge for index, edge in enumerate(edges) if mask & (1 << index)}
               for mask in range(16)]
    query = ("A", "B", "C")
    counts = Counter()
    for left, right in combinations_with_replacement(range(16), 2):
        actual = compare(((mappings, subsets[left]), (mappings, subsets[right])))

        # Independent check on this topology. Bits 0 and 2 enter a B action.
        separate = projected(left) or projected(right)
        pooled = joined(left | right)
        if joined(left) or joined(right):
            expected = "coherent"
        elif separate and pooled:
            expected = "either_relaxation"
        elif separate:
            expected = "projection_only"
        elif pooled:
            expected = "pooling_only"
        elif projected(left | right):
            expected = "both_required"
        else:
            expected = "no_answer"
        if {name for name, queries in actual.items() if query in queries} != {expected} - {"no_answer"}:
            raise AssertionError(f"Edge-subset oracle disagrees for masks {left}, {right}")
        counts[expected] += 1
    return {"pairs": sum(counts.values()), "counts": dict(counts)}


def run():
    recorded = {}
    for group in GROUPS:
        _, profiles = comparison_context(group)
        graphs = [(mappings, {(row["source_event"], row["target_event"]) for row in relations})
                  for mappings, relations in profiles.values()]
        vocabulary = {label for mappings, _ in graphs for labels in mappings.values() for label in labels}
        categories = compare(graphs)
        query_count = len(vocabulary) ** 3
        recorded[group] = {
            "profiles": list(profiles),
            "queries": query_count,
            "no_answer": query_count - sum(map(len, categories.values())),
            "answers": {name: sorted(map(list, queries)) for name, queries in categories.items()},
        }
    return {"finite": finite_comparison(), "recorded": recorded}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8", newline="\n")
    elif result != json.loads(RESULTS.read_bytes()):
        raise SystemExit("Representation comparison differs from the recorded results")
    else:
        print("Reproduced the comparison of action identity and profile separation.")


if __name__ == "__main__":
    main()
