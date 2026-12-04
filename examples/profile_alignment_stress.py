"""Test pooling sensitivity to controlled changes in cross-profile action IDs."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from examples.profile_coherence import ROOT, enumerate_witnesses, witness_masks
from examples.profile_ordering_stress import ordering_edges
from examples.profile_uncertainty import compare, enumerated_reference_ranks
from scripts.compare_sequence_profiles import GROUPS, comparison_context

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/alignment_stress_results.json"


def relabel(graph, replacements):
    mappings, edges = graph
    return ({replacements.get(node, node): labels for node, labels in mappings.items()},
            {(replacements.get(a, a), replacements.get(b, b)) for a, b in edges})


def evaluate(profiles):
    graphs = [(mappings, ordering_edges(relations)) for mappings, relations in profiles.values()]
    vocabulary = sorted({label for mappings, _ in graphs for labels in mappings.values() for label in labels})
    queries = tuple(product(vocabulary, repeat=3))
    reference = [enumerated_reference_ranks(*graph, queries, vocabulary) for graph in graphs]
    all_profiles = (1 << len(graphs)) - 1
    membership = Counter(node for mappings, _ in graphs for node in mappings)
    fresh = "detached-action"
    while fresh in membership:
        fresh += "-"

    baseline = compare(graphs, vocabulary, reference)
    shared = sum(mask == all_profiles for mask in witness_masks(graphs).values())
    families = {}
    for family in ("detach", "swap"):
        counts = Counter(interventions=0, with_status_promotion=0, with_pooled_only_known=0,
                         with_pooled_only_possible=0, with_fewer_shared_known=0)
        example = None
        for index, (name, graph) in enumerate(zip(profiles, graphs, strict=True)):
            ids = sorted(node for node in graph[0] if membership[node] > 1)
            moves = ({a: fresh} for a in ids) if family == "detach" else (
                {a: b, b: a} for a, b in combinations(ids, 2))
            for replacement in moves:
                candidate = graphs.copy()
                candidate[index] = relabel(graph, replacement)
                if enumerated_reference_ranks(*candidate[index], queries, vocabulary) != reference[index]:
                    raise AssertionError("Renaming changed a within-profile query answer")
                result = compare(candidate, vocabulary, reference)
                masks = witness_masks(candidate)
                shared_after = len(set.intersection(*(enumerate_witnesses(*profile) for profile in candidate)))
                if shared_after != sum(mask == all_profiles for mask in masks.values()):
                    raise AssertionError("Shared witnesses differ from direct intersection")
                counts["interventions"] += 1
                counts["with_status_promotion"] += bool(result["promotions"])
                counts["with_pooled_only_known"] += bool(result["witness_counts"]["known"]["pooled_only"])
                counts["with_pooled_only_possible"] += bool(result["witness_counts"]["possible"]["pooled_only"])
                counts["with_fewer_shared_known"] += shared_after < shared
                if example is None and result["witness_counts"]["known"]["pooled_only"]:
                    path, query = min(witness for witness, mask in masks.items() if not mask)
                    example = {"changed_profile": name, "replacements": replacement,
                               "occurrences": list(path), "query": list(query),
                               "promotions": result["promotions"]}
        families[family] = {"counts": dict(counts), "first_pooled_only_known_example": example}
    return {"queries": len(queries), "baseline": baseline["witness_counts"],
            "baseline_shared_known": shared, "interventions": families}


def run():
    return {group: evaluate(comparison_context(group)[1]) for group in GROUPS}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="")
    elif result != json.loads(RESULTS.read_bytes()):
        raise SystemExit("Action-alignment stress differs from recorded results")
    else:
        print("Reproduced single-profile action detachments and swaps.")
