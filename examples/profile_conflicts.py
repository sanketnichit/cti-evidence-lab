"""Explain why a pooled witness belongs to no recorded interpretation."""
import argparse
import json
from collections import Counter
from functools import reduce
from itertools import combinations, combinations_with_replacement
from math import factorial, prod
from operator import and_
from pathlib import Path

from examples.profile_coherence import ROOT, finite_profiles, witness_masks

RESULTS = ROOT / "research/experiments/profile_coherence_v0.2/conflict_results.json"


def witness_facts(path, query):
    return (("before", *path[:2]), ("before", *path[1:]),
            *(("label", node, label) for node, label in zip(path, query)))


def contains(profile, fact):
    mappings, edges = profile
    kind, first, second = fact
    return (first, second) in edges if kind == "before" else second in mappings.get(first, ())


def explain(profiles, path, query):
    facts = witness_facts(path, query)
    coverage = [set(i for i, profile in enumerate(profiles) if contains(profile, fact)) for fact in facts]
    if any(not members for members in coverage) or set.intersection(*coverage):
        raise ValueError("Expected a pooled witness with no supporting profile")
    for size in range(2, len(facts) + 1):
        cores = [indexes for indexes in combinations(range(len(facts)), size)
                 if not set.intersection(*(coverage[i] for i in indexes))]
        if cores:
            return {
                "facts": [{"kind": kind, "arguments": [first, second],
                           "profiles": [i + 1 for i in sorted(members)]}
                          for (kind, first, second), members in zip(facts, coverage)],
                "minimum_size": size,
                "minimum_conflicts": [[i + 1 for i in core] for core in cores],
            }
    raise AssertionError("An incompatible full witness must contain a conflict")


def count_conflicts(profiles, sizes, fact_types):
    """Tally one size per pooled-only witness and one type per minimum conflict."""
    higher_order = None
    for (path, query), mask in sorted(witness_masks(profiles).items()):
        if mask:
            continue
        conflict = explain(profiles, path, query)
        sizes[str(conflict["minimum_size"])] += 1
        if conflict["minimum_size"] > 2 and higher_order is None:
            higher_order = {"occurrences": list(path), "query": list(query), "conflict": conflict}
        for indices in conflict["minimum_conflicts"]:
            kinds = sorted(conflict["facts"][index - 1]["kind"] for index in indices)
            fact_types[" + ".join(kinds)] += 1
    return higher_order


def finite_check():
    counts = Counter()
    for profiles in combinations_with_replacement(finite_profiles(), 2):
        for (path, query), mask in witness_masks(profiles).items():
            if mask:
                continue
            result = explain(profiles, path, query)
            facts = witness_facts(path, query)
            # With two profiles, a pooled false witness must have a fact
            # exclusive to each profile. Compare against all such fact pairs.
            expected = [[a + 1, b + 1] for a, b in combinations(range(5), 2)
                        if all(not (contains(profile, facts[a]) and contains(profile, facts[b]))
                               for profile in profiles)]
            if result["minimum_conflicts"] != expected or result["minimum_size"] != 2:
                raise AssertionError("Conflict explanation differs from direct pair enumeration")
            counts[str(result["minimum_size"])] += 1
    return dict(counts)


def omit_one_controls():
    path, query = ("u", "v", "w"), ("A", "B", "C")
    facts = witness_facts(path, query)
    controls = {}
    for size in (3, 4, 5):
        profiles = []
        for omitted in range(size):
            labels = {node: set() for node in path}
            edges = set()
            for i, (kind, first, second) in enumerate(facts):
                if i == omitted:
                    continue
                if kind == "before":
                    edges.add((first, second))
                else:
                    labels[first].add(second)
            profiles.append((labels, edges))
        if witness_masks(profiles).get((path, query)) != 0:
            raise AssertionError("The designed witness should exist only in the pool")
        result = explain(profiles, path, query)
        if result["minimum_conflicts"] != [list(range(1, size + 1))]:
            raise AssertionError("Expected exactly the first facts to conflict")
        controls[str(size)] = result
    return controls


def count_patterns_by_profile(fact_count, profile_count):
    """Count conflict sizes by assigning fact subsets to whole profiles."""
    facts = range(fact_count)
    passes = []
    for size in range(1, fact_count + 1):
        required = list(combinations(facts, size))
        masks = []
        # Exclude complete profiles, which would make the full witness compatible.
        for subset in range((1 << fact_count) - 1):
            present = {fact for fact in facts if subset & (1 << fact)}
            masks.append(sum(1 << i for i, group in enumerate(required)
                             if present.issuperset(group)))
        states = {0: 1}
        for _ in range(profile_count):
            next_states = Counter()
            for covered, count in states.items():
                for mask in masks:
                    next_states[covered | mask] += count
            states = next_states
        passes.append(states.get((1 << len(required)) - 1, 0))

    # The smallest absent group has size k if all (k-1)-groups are present.
    return {str(size): before - after
            for size, (before, after) in enumerate(zip(passes, passes[1:]), start=2)
            if before != after}


def support_pattern_counts():
    """Enumerate possible nonempty support sets for the five ordered witness facts."""
    fact_count = 5
    results = {}
    for profile_count in range(2, 6):
        counts = Counter()
        compatible = 0
        full_mask = (1 << profile_count) - 1
        for masks in combinations_with_replacement(range(1, full_mask + 1), fact_count):
            # Fact labels affect multiplicity, while consistency is invariant to their order.
            weight = factorial(fact_count) // prod(factorial(n) for n in Counter(masks).values())
            if reduce(and_, masks):
                compatible += weight
                continue
            size = next(size for size in range(2, min(fact_count, profile_count) + 1)
                        if any(reduce(and_, subset) == 0 for subset in combinations(masks, size)))
            counts[str(size)] += weight
        total = full_mask ** fact_count
        expected = count_patterns_by_profile(fact_count, profile_count)
        if counts != expected or compatible != total - sum(expected.values()):
            raise AssertionError("Support pattern counts disagree with profile-wise enumeration")
        results[str(profile_count)] = {
            "ordered_patterns": total,
            "compatible_patterns": compatible,
            "incompatible_patterns_by_minimum_size": dict(counts),
            "incompatible_patterns_accepted_by_pairwise_check": sum(
                count for size, count in counts.items() if size != "2"
            ),
        }
    return results


def run():
    return {"finite_minimum_size_counts": finite_check(), "omit_one_controls": omit_one_controls(),
            "support_patterns": support_pattern_counts()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    elif result != json.loads(RESULTS.read_bytes()):
        raise SystemExit("Profile conflict explanations differ from the recorded results")
    else:
        print("Reproduced minimum conflicts for pooled witnesses.")


if __name__ == "__main__":
    main()
