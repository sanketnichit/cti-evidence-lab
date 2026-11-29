import unittest

from examples.profile_uncertainty import compare


class ProfileUncertaintyTests(unittest.TestCase):
    def test_singleton_bound_leaves_a_withheld_mapping_unresolved(self):
        known = {"u": {"A"}, "v": {"B"}, "w": {"C"}}
        profiles = [
            ({**known, "v": set()}, {("u", "v"), ("v", "w")}),
            (known, {("u", "v")}),
        ]
        opened = compare(profiles, ("A", "B", "C"))
        bounded = compare(profiles, ("A", "B", "C"), domains=[{"v": {"B"}}, {}])
        self.assertEqual(opened["coherent"]["UNRESOLVED_MAPPING"], 3)
        self.assertEqual(bounded["coherent"]["UNRESOLVED_MAPPING"], 1)
        self.assertEqual(bounded["coherent"]["SUPPORTED"], 0)
        self.assertEqual(bounded["promotions"], {
            "UNRESOLVED_MAPPING -> SUPPORTED": {"count": 1, "example_query": ["A", "B", "C"]},
        })
