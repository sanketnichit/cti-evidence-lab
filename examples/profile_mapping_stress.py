"""Test pooling after replacing one known mapping in one recorded profile."""
import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path

from examples.profile_coherence import ROOT, compare, witness_masks
from examples.profile_conflicts import count_conflicts, explain
from examples.profile_uncertainty import compare as compare_uncertainty, enumerated_reference_ranks, labels_for_action
from scripts.compare_sequence_profiles import GROUPS, comparison_context

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/mapping_stress_results.json"


def mapping_withdrawals(names, graphs, vocabulary):
    queries = tuple(product(vocabulary, repeat=3))

    original = [enumerated_reference_ranks(mappings, edges, queries, vocabulary) for mappings, edges in graphs]
    baseline = compare_uncertainty(graphs, vocabulary, original)
    if baseline["promotions"]:
        raise AssertionError("Expected all baseline query statuses to agree")
    counts = Counter(withdrawals=0, with_promotions=0, with_pooled_only_possible_witness=0)
    promotions = Counter()
    examples = {}
    coverage = Counter(scenarios_with_a_bound=0, bounds_excluding_original=0)
    bounded_promotions = Counter()
    bounded_scenarios = 0
    for index, (mappings, edges) in enumerate(graphs):
        for action, labels in sorted(mappings.items()):
            if len(labels) != 1:
                continue
            withheld = {**mappings, action: set()}
            modified = graphs.copy()
            modified[index] = (withheld, edges)
            expected = original.copy()
            expected[index] = enumerated_reference_ranks(withheld, edges, queries, vocabulary)
            result = compare_uncertainty(modified, vocabulary, expected)
            observed = labels_for_action(action, (other for i, (other, _) in enumerate(graphs) if i != index))
            bounded = result
            if observed:
                coverage["scenarios_with_a_bound"] += 1
                coverage["bounds_excluding_original"] += not labels <= observed
                domains = [{} for _ in names]
                domains[index][action] = observed
                expected[index] = enumerated_reference_ranks(withheld, edges, queries, vocabulary, domains[index])
                bounded = compare_uncertainty(modified, vocabulary, expected, domains=domains)
            bounded_scenarios += bool(bounded["promotions"])
            bounded_promotions.update({status: row["count"] for status, row in bounded["promotions"].items()})
            counts["withdrawals"] += 1
            counts["with_promotions"] += bool(result["promotions"])
            counts["with_pooled_only_possible_witness"] += bool(result["witness_counts"]["possible"]["pooled_only"])
            for status, row in result["promotions"].items():
                promotions[status] += row["count"]
                examples.setdefault(status, {
                    "profile": names[index], "action": action, "original": next(iter(labels)),
                    "query": row["example_query"],
                })
    return {
        "counts": dict(counts), "promotion_instances": dict(promotions), "examples": examples,
        "other_profile_bounds": {
            **coverage, "with_promotions": bounded_scenarios, "promotion_instances": dict(bounded_promotions),
        },
    }


def evaluate(profiles):
    names = list(profiles)
    graphs = [
        (mappings, {(row["source_event"], row["target_event"]) for row in relations})
        for mappings, relations in profiles.values()
    ]
    vocabulary = sorted({label for mappings, _ in graphs for labels in mappings.values() for label in labels})
    baseline = compare(graphs)
    counts = {"substitutions": 0, "with_pooled_only_witness": 0, "with_pooled_only_query": 0,
              "pooled_only_witness_instances": 0, "pooled_only_query_instances": 0}
    examples = {}
    sizes, fact_types = Counter(), Counter()
    for index, (mappings, edges) in enumerate(graphs):
        for action, labels in sorted(mappings.items()):
            if len(labels) != 1:
                continue
            for replacement in vocabulary:
                if replacement in labels:
                    continue
                modified = graphs.copy()
                modified[index] = ({**mappings, action: {replacement}}, edges)
                result = compare(modified)
                false_witnesses = result["witnesses_in_no_profile"]
                false_queries = result["union_only_queries"]
                counts["substitutions"] += 1
                counts["with_pooled_only_witness"] += bool(false_witnesses)
                counts["with_pooled_only_query"] += bool(false_queries)
                counts["pooled_only_witness_instances"] += false_witnesses
                counts["pooled_only_query_instances"] += len(false_queries)
                if false_witnesses:
                    higher_order = count_conflicts(modified, sizes, fact_types)
                    if higher_order:
                        examples.setdefault("higher_order_conflict", {
                            "profile": names[index], "action": action, "replacement": replacement,
                            "original": next(iter(labels)), **higher_order,
                        })
                category = "pooled_only_query" if false_queries else "pooled_only_witness_without_query_change"
                if false_witnesses and category not in examples:
                    path, query = min(
                        witness for witness, mask in witness_masks(modified).items()
                        if not mask and (not false_queries or list(witness[1]) in false_queries)
                    )
                    examples[category] = {
                        "profile": names[index], "action": action, "replacement": replacement,
                        "original": next(iter(labels)), "occurrences": list(path), "query": list(query),
                        "conflict": explain(modified, path, query),
                    }
    if sum(sizes.values()) != counts["pooled_only_witness_instances"]:
        raise AssertionError("The conflict audit must account for every pooled-only known witness")
    return {"baseline": baseline, "profiles": names, "vocabulary": vocabulary, "counts": counts, "examples": examples,
            "known_conflicts": {"minimum_sizes": dict(sizes), "fact_types": dict(fact_types)},
            "mapping_withdrawals": mapping_withdrawals(names, graphs, vocabulary)}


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
        raise SystemExit("Mapping stress results differ from the recorded results")
    else:
        print("Reproduced recorded-profile mapping substitutions and withdrawals.")
