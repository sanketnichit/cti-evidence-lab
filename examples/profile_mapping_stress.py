"""Test pooling after replacing one known mapping in one recorded profile."""
import argparse
import json
from pathlib import Path

from examples.profile_coherence import ROOT, compare, witness_masks
from examples.profile_conflicts import explain
from scripts.compare_sequence_profiles import GROUPS, comparison_context

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/mapping_stress_results.json"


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
    return {"baseline": baseline, "profiles": names, "vocabulary": vocabulary, "counts": counts, "examples": examples}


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
        print("Reproduced all recorded-profile mapping substitutions.")
