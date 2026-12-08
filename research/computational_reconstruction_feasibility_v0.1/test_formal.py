"""Constructed checks for identifiability, parsimony and bounded solver scaling."""

from collections import Counter
from importlib.util import find_spec
import itertools
import json
from pathlib import Path
import time
import unittest

from model import Observation, enumerate_worlds, solve_smt


STATES = {
    "necessary": {True}, "excluded": {False}, "ambiguous": {True, False}, "inconsistent": set(),
}


class FormalChecks(unittest.TestCase):
    def test_unidentifiable_partition_can_have_identifiable_probe(self):
        observed = Observation(tuple("ABCDD"), ((0, (0,), (1,)), (1, (1,), (2,))))
        result = enumerate_worlds(observed, [(0, 1)])
        self.assertEqual(result["partitions"], 2)
        self.assertEqual(result["all"], ["necessary"])

    def test_minimum_can_both_hide_and_force_support(self):
        # Distinctness path on four B mentions x-z-w-y.
        observed = Observation(tuple("ABBBBC"), ((0, (0,), (1,)), (1, (4,), (5,))),
                               ((1, 2, False), (2, 3, False), (3, 4, False)))
        result = enumerate_worlds(observed, [(0, 1)])
        self.assertEqual((result["min_blocks"], result["all"], result["min"]), (4, ["ambiguous"], ["excluded"]))
        merged = Observation(tuple("ABBC"), ((0, (0,), (1,)), (1, (2,), (3,))))
        result = enumerate_worlds(merged, [(0, 1)])
        self.assertEqual((result["min_blocks"], result["all"], result["min"]), (3, ["ambiguous"], ["necessary"]))

    def test_exhaustive_hint_relaxation_preserves_sound_bounds(self):
        check = exhaustive()
        self.assertEqual(check["hint_edge_designs"], 6750)
        self.assertGreater(check["feasible_bound_comparisons"], 0)

    @unittest.skipUnless(find_spec("z3") is not None, "optional isolated Z3 solver unavailable")
    def test_independent_z3_matches_small_controls(self):
        probes = [(0, 1)]
        for hints in ((), ((1, 2, True),), ((1, 2, False),)):
            for duplicate in ((), ((2, (1,), (0,)),)):
                observed = Observation(tuple("ABBC"), ((0, (0,), (1,)), (1, (2,), (3,))) + duplicate, hints)
                expected, actual = enumerate_worlds(observed, probes), solve_smt(observed, probes)
                self.assertEqual(actual, {k: expected[k] for k in actual})

    def test_node_merge_expands_candidate_domain(self):
        base = Observation(tuple("ABBC"), ((0, (0,), (1,)), (1, (2,), (3,))), ((1, 2, False),))
        merged = Observation(base.types, ((0, (0,), (1, 2)), (1, (1, 2), (3,))), base.hints)
        self.assertEqual(enumerate_worlds(base, [(0, 1)])["all"], ["excluded"])
        self.assertEqual(enumerate_worlds(merged, [(0, 1)])["all"], ["ambiguous"])


def fixed_anchor_result(observed, probe):
    """Contraction and pairwise reachability reference for singleton domains."""
    n = len(observed.types)
    representative = list(range(n))
    for u, v, equal in observed.hints:
        if equal:
            source, target = representative[u], representative[v]
            representative = [target if k == source else k for k in representative]
    group_types = {(representative[i], t) for i, t in enumerate(observed.types)}
    groups = set(representative)
    different = {frozenset((representative[u], representative[v]))
                 for u, v, equal in observed.hints if not equal}
    if len(group_types) != len(groups) or any(len(pair) == 1 for pair in different):
        return False, "inconsistent"
    rows = {i: (representative[left[0]], representative[right[0]]) for i, left, right in observed.rows}
    reached = {g: set() for g in groups}
    for u, v in rows.values():
        reached[u].add(v)
    for x in groups:
        for u in groups:
            if x in reached[u]:
                reached[u].update(reached[x])
    if any(g in reached[g] for g in groups):
        return False, "inconsistent"

    def compatible(u, v):
        return (observed.types[u] == observed.types[v] and frozenset((u, v)) not in different
                and v not in reached[u] and u not in reached[v])

    unique = not any(compatible(u, v) for u, v in itertools.combinations(groups, 2))
    middle_left = rows[probe[0]][1]
    middle_right = rows[probe[1]][0]
    decision = ("necessary" if middle_left == middle_right else
                "ambiguous" if compatible(middle_left, middle_right) else "excluded")
    return unique, decision


def exhaustive():
    votes = Counter()
    indices = range(3)
    pairs = tuple(itertools.combinations(indices, 2))
    rows = tuple((i, (u,), (v,)) for i, (u, v) in enumerate(itertools.permutations(indices, 2)))
    # Two nominated distinct rows, plus every single possible additional row.
    for types in ("AAA", "AAB", "ABA", "ABB", "ABC"):
        for i, j in itertools.permutations(range(len(rows)), 2):
            for more in (None, *[k for k in range(len(rows)) if k not in (i, j)]):
                selected = (rows[i], rows[j]) + (() if more is None else (rows[more],))
                loose = enumerate_worlds(Observation(tuple(types), selected), [(i, j)])
                for code in range(9):
                    first, second = divmod(code, 3)
                    # Sweep nine combinations per design, leave the third pair unrestricted.
                    hints = tuple((*pair, value == 1) for pair, value in zip(pairs, (first, second, 0)) if value)
                    observed = Observation(tuple(types), selected, hints)
                    exact = enumerate_worlds(observed, [(i, j)])
                    unique, fixed = fixed_anchor_result(observed, (i, j))
                    assert fixed == exact["all"][0]
                    assert unique == (exact["partitions"] == 1)
                    votes["hint_edge_designs"] += 1
                    votes["fixed_anchor_validations"] += 1
                    if exact["base"] != "sat":
                        continue
                    votes["feasible_bound_comparisons"] += 1
                    assert STATES[exact["all"][0]] <= STATES[loose["all"][0]]
                    assert exact["partitions"] <= loose["partitions"]
                    if exact["partitions"] > 1 and exact["all"][0] in {"necessary", "excluded"}:
                        votes["identifiable_probe_nonunique_partition"] += 1
    return dict(votes)


def stress():
    results = []
    for n in (3, 4, 5, 6, 7):
        domain = tuple(range(n))
        observed = Observation(tuple("A"*n), ((0, domain, domain), (1, domain, domain)))
        t = time.perf_counter()
        exact = enumerate_worlds(observed, [(0, 1)])
        enum_seconds = time.perf_counter() - t
        t = time.perf_counter()
        smt = solve_smt(observed, [(0, 1)])
        smt_seconds = time.perf_counter() - t
        if exact["base"] != "unknown":
            assert smt == {k: exact[k] for k in smt}
        results.append({"mentions": n, "rows": 2, "enum_seconds": enum_seconds, "smt_seconds": smt_seconds,
                        "examined": exact["tried"], "enum": exact["all"][0], "smt": smt["all"][0],
                        "minimum_smt": smt["min"][0]})
    return results


if __name__ == "__main__":
    print(json.dumps({"exhaustive": exhaustive(), "synthetic_scaling": stress()}, indent=2))
