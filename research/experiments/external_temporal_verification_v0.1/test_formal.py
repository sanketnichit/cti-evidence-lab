"""Tests for formal, metamorphic and independent topology checks."""

from copy import deepcopy
from itertools import combinations, product
import unittest

from audit_deposit import shortest_cycle, topology
from compare_controls import controls, occurrence, world
from check_realizability import realize, verify_assignment
from oracle import solve, verify_world


class TopologyTests(unittest.TestCase):
    def test_self_loops_and_reciprocal_components(self):
        nodes = ["a", "b", "c", "d"]
        edges = [("a", "b"), ("b", "a"), ("b", "c"), ("c", "c")]
        result = topology(nodes, edges)
        self.assertEqual(result["cyclic_sccs"], [["a", "b"], ["c"]])
        self.assertEqual(result["reciprocal_pairs"], [["a", "b"]])
        self.assertEqual(result["self_loops"], ["c"])
        self.assertEqual(shortest_cycle(edges), ("c", "c"))
        self.assertEqual(topology(nodes[::-1], edges[::-1] + edges), result)

    def test_all_three_node_simple_digraphs_against_dfs(self):
        nodes = ("a", "b", "c")
        choices = list(product(nodes, repeat=2))
        for bits in product((False, True), repeat=len(choices)):
            edges = [pair for include, pair in zip(bits, choices) if include]

            def visited(source):
                stack = [b for a, b in edges if a == source]
                found = set()
                while stack:
                    v = stack.pop()
                    if v not in found:
                        found.add(v)
                        stack.extend(b for a, b in edges if a == v)
                return found

            reachable = {a: visited(a) for a in nodes}
            actual = {tuple(group) for group in topology(nodes, edges)["sccs"]}
            expected = {tuple(b for b in nodes if a == b or
                              (b in reachable[a] and a in reachable[b])) for a in nodes}
            self.assertEqual(actual, expected)


class OracleTests(unittest.TestCase):
    def test_two_slots_break_a_reciprocal_pair_under_explicit_relaxation(self):
        nodes = {"a", "b"}
        edges = [("a", "b", "1"), ("b", "a", "2")]
        self.assertEqual(realize(nodes, edges, 1)["status"], "unsat")
        result = realize(nodes, edges, 2)
        self.assertEqual(result["status"], "sat")
        cert = result["witness"]
        verify_assignment(nodes, edges, 2, cert)
        cert["bindings"]["2"] = [0, 2]
        with self.assertRaises(ValueError):
            verify_assignment(nodes, edges, 2, cert)

    def test_enumerated_dags_against_occurrence_join(self):
        nodes = ("a", "b", "c", "d")
        options = list(combinations(nodes, 2))
        query = ("A", "B", "C")
        labels = dict(zip(nodes, ("A", "B", "B", "C")))
        for bits in product((False, True), repeat=len(options)):
            w = world(labels, [p for p, include in zip(options, bits) if include])
            self.assertEqual(solve([w], query)["status"], occurrence([w], query))

    def test_frozen_controls_and_occurrence_relabeling(self):
        for _, query, profiles, expected, order_expected in controls():
            self.assertEqual(solve(profiles, query)["status"], expected)
            self.assertEqual(solve(profiles, query, "order")["status"], order_expected)
            renamed = [{"labels": {"occ-" + v: labels for v, labels in w["labels"].items()},
                        "before": [("occ-" + b, "occ-" + a) for b, a in reversed(w["before"])]}
                       for w in reversed(profiles)]
            self.assertEqual(solve(renamed, query)["status"], expected)

    def test_tampered_world_rejected_and_missing_order_has_both_worlds(self):
        _, query, profiles, *_ = next(c for c in controls() if c[0] == "missing_order")
        result = solve(profiles, query, "order")
        positive, negative = result["positive_world"], result["negative_world"]
        self.assertTrue(verify_world(profiles, query, "order", positive))
        self.assertFalse(verify_world(profiles, query, "order", negative))
        for key, value in (("witness", None), ("input_sha256", "0" * 64),
                           ("times", {"a": 2, "b": 0, "c": 1}),
                           ("times", {"a": 0, "b": 1, "c": 3}),
                           ("interpretation", True)):
            changed = deepcopy(positive)
            changed[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_world(profiles, query, "order", changed)
        with self.assertRaises(ValueError):
            verify_world(profiles, query, "explicit", positive)


if __name__ == "__main__":
    unittest.main()
