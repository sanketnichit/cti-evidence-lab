import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from verify_attempts import (Edge, compatible, edge_truth, exact_membership, graph_labels,
                             ordered_blocks, parse_dot, reference_labels, score)


def edge(a, b, start="02", end="01", attacker=None, color="maroon"):
    return Edge(a, b, color, f"01/01/20, 00:00:{start}", f"01/01/20, 00:00:{end}",
                int(start) - int(end), attacker)


class WitnessChecks(unittest.TestCase):
    def test_contiguous_and_subsequence_are_distinct(self):
        trace = ("A", "B", "A", "C")
        self.assertTrue(exact_membership([trace], ("A", "A", "C"), "subsequence"))
        self.assertFalse(exact_membership([trace], ("A", "A", "C"), "contiguous"))
        self.assertFalse(exact_membership([trace], ("A", "A", "A"), "subsequence"))
        for mode in ("contiguous", "subsequence"):
            self.assertEqual(reference_labels([trace], mode), {
                q for q in [("A", "A", "C"), ("A", "B", "A"), ("A", "B", "C"), ("B", "A", "C")]
                if exact_membership([trace], q, mode)
            })

    def test_graph_control_allows_cross_attempt_composition(self):
        arcs = {"A": {"M"}, "B": {"M"}, "M": {"C", "D"}}
        self.assertIn(("A", "M", "D"), graph_labels(arcs, "contiguous"))
        self.assertFalse(exact_membership([("A", "M", "C"), ("B", "M", "D")],
                                          ("A", "M", "D"), "contiguous"))

    def test_statement_order_recovers_two_equal_time_attempts(self):
        rows = [edge("A", "M", attacker="a"), edge("M", "O", end="02"),
                edge("B", "M", attacker="a"), edge("M", "O", end="02")]
        self.assertEqual(ordered_blocks(rows, {"O"}), [[0, 1], [2, 3]])
        self.assertIsNone(ordered_blocks(rows[1:], {"O"}))
        self.assertIsNone(ordered_blocks(rows[:-1], {"O"}))

    def test_scope_start_marker_and_time_compatibility(self):
        left = edge("A", "M", attacker="a")
        self.assertTrue(compatible(left, edge("M", "O", "03", "03"), {"O"}))
        self.assertFalse(compatible(left, edge("M", "O", "03", "03", color="orange"), {"O"}))
        self.assertFalse(compatible(left, edge("M", "O", "03", "01"), {"O"}))
        self.assertFalse(compatible(left, edge("M", "O", "03", "03", attacker="b"), {"O"}))
        self.assertFalse(compatible(left, edge("M", "O", "03", "03"), {"M", "O"}))

    def test_duplicate_metadata_can_leave_edge_provenance_unresolved(self):
        left = [(0, 0)]
        self.assertTrue(edge_truth(left, [(0, 1)]))
        self.assertFalse(edge_truth(left, [(1, 1)]))
        self.assertIsNone(edge_truth(left, [(0, 1), (1, 1)]))
        self.assertIsNone(edge_truth(left, [(0, 0)]))

    def test_unknowns_and_abstentions_have_separate_denominators(self):
        s = score({0: True, 1: False, 2: None, 3: True, 4: False},
                  {0: True, 1: True, 2: True, 3: None, 4: False})
        self.assertEqual(s["false_support_denominator"], 2)
        self.assertEqual(s["reference_positives"], 2)
        self.assertEqual(s["assertions_on_unknown_reference"], 1)
        self.assertEqual(s["abstain_positive"], 1)
        self.assertEqual(s["coverage"], 0.8)

    def test_parser_retains_parallel_statements_and_separates_summary(self):
        native_edge = ('"X\nhttp" -> "O" [ label="start_next: 01/01/20, 00:00:02\n'
                       'gap: 0sec\nend_prev: 01/01/20, 00:00:02"][ color=maroon]')
        summary = '"O" -> "Victim: 192.0.2.1\nObjective"'
        with TemporaryDirectory() as directory:
            path = Path(directory) / "sample.dot"
            path.write_text(f"digraph test {{\n{summary}\n{native_edge}\n{native_edge}\n}}\n",
                            encoding="utf-8")
            edges, objectives, excluded = parse_dot(path, "192.0.2.1")
            self.assertEqual(len(edges), 2)
            self.assertEqual(edges[0], edges[1])
            self.assertEqual((objectives, excluded), ({"O"}, 1))
            with self.assertRaises(ValueError):
                parse_dot(path, "192.0.2.2")


if __name__ == "__main__":
    unittest.main()
