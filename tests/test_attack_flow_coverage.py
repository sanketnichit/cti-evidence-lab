import unittest

from examples.attack_flow_coverage import coverage


class AttackFlowCoverageTests(unittest.TestCase):
    def test_requires_strict_order_for_both_hops_and_single_native_labels(self):
        mappings = {"a": {"A"}, "b": {"B"}, "c": {"C"}}
        edges = [{"source_event": a, "target_event": b} for a, b in (("a", "b"), ("b", "c"))]
        actions = [
            {"event_id": "a", "execution_end": "2026-01-01T10:00:00Z"},
            {"event_id": "b", "execution_start": "2026-01-01T12:01:00+02:00", "execution_end": "2026-01-01T10:02:00Z"},
            {"event_id": "c", "execution_start": "2026-01-01T10:03:00Z"},
        ]
        self.assertEqual(coverage(mappings, edges, actions)["known_witnesses_checkable_from_native_fields"], 1)
        actions[2]["execution_start"] = "2026-01-01T10:02:00Z"
        self.assertEqual(coverage(mappings, edges, actions)["known_witnesses_checkable_from_native_fields"], 0)
        actions[2]["execution_start"] = "2026-01-01T10:03:00Z"
        mappings["b"].add("OTHER")
        self.assertEqual(coverage(mappings, edges, actions)["known_witnesses_checkable_from_native_fields"], 0)
