"""Measure pooling under one ordering-row withdrawal from one profile."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path

from examples.profile_coherence import ROOT
from examples.profile_conflicts import count_conflicts
from examples.profile_uncertainty import compare, enumerated_reference_ranks
from scripts.compare_sequence_profiles import GROUPS, compare_query, comparison_context

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/ordering_stress_results.json"


def ordering_edges(relations):
    return {(row["source_event"], row["target_event"]) for row in relations}


def evaluate(profiles):
    graphs = [(mappings, ordering_edges(relations)) for mappings, relations in profiles.values()]
    vocabulary = sorted({label for mappings, _ in graphs for labels in mappings.values() for label in labels})
    queries = tuple(product(vocabulary, repeat=3))
    direct = [enumerated_reference_ranks(m, e, queries, vocabulary) for m, e in graphs]
    baseline = compare(graphs, vocabulary, direct)
    counts = Counter(withdrawals=0, with_promotions=0, with_pooled_only_known_witness=0,
                     with_pooled_only_possible_witness=0)
    promotions = Counter()
    examples = {}
    sizes = {kind: Counter() for kind in ("known", "possible")}
    fact_types = {kind: Counter() for kind in sizes}
    higher_order_examples = {}
    for index, (name, (mappings, relations)) in enumerate(profiles.items()):
        for removed in relations:
            relation_id = removed["relation_id"]
            remaining = [row for row in relations if row["relation_id"] != relation_id]
            edges = ordering_edges(remaining)
            modified = graphs.copy()
            modified[index] = (mappings, edges)
            expected = direct.copy()
            expected[index] = enumerated_reference_ranks(mappings, edges, queries, vocabulary)
            result = compare(modified, vocabulary, expected)
            counts["withdrawals"] += 1
            counts["with_promotions"] += bool(result["promotions"])
            for kind in ("known", "possible"):
                counts[f"with_pooled_only_{kind}_witness"] += bool(result["witness_counts"][kind]["pooled_only"])
                if result["witness_counts"][kind]["pooled_only"]:
                    inputs = modified if kind == "known" else [
                        ({node: labels or vocabulary for node, labels in m.items()}, e) for m, e in modified
                    ]
                    higher_order = count_conflicts(inputs, sizes[kind], fact_types[kind])
                    if higher_order:
                        higher_order_examples.setdefault(kind, {
                            "profile": name, "removed_relation": relation_id, **higher_order,
                        })
            for status, row in result["promotions"].items():
                promotions[status] += row["count"]
                if status not in examples:
                    query = row["example_query"]
                    answer = compare_query({**profiles, name: (mappings, remaining)}, query, summary_only=True)
                    before, after = status.split(" -> ")
                    if (answer["best_profile_status"], answer["pooled_status"]) != (before, after):
                        raise AssertionError("Worked example disagrees with the enumerated comparison")
                    kind = "known" if after == "SUPPORTED" else "possible"
                    examples[status] = {
                        "profile": name, "removed_relation": relation_id, "query": query,
                        "coherent_status": answer["best_profile_status"], "pooled_status": answer["pooled_status"],
                        "incompatible_witnesses": [
                            witness for witness in answer["pooled_witnesses"][kind]
                            if not witness["supporting_profiles"]
                        ],
                    }
    return {
        "baseline": baseline, "profiles": list(profiles), "counts": dict(counts),
        "promotion_instances": dict(promotions), "examples": examples,
        "conflicts": {kind: {"minimum_sizes": dict(sizes[kind]), "fact_types": dict(fact_types[kind])} for kind in sizes},
        "higher_order_examples": higher_order_examples,
    }


def run():
    return {group: evaluate(comparison_context(group)[1]) for group in GROUPS}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    elif result != json.loads(RESULTS.read_bytes()):
        raise SystemExit("Ordering stress differs from recorded results")
    else:
        print("Reproduced all single-profile ordering withdrawals.")
