import unittest

from src.record_json import load_object, same_record


class RecordJsonTests(unittest.TestCase):
    def test_parser_requires_unambiguous_finite_json_objects(self):
        self.assertEqual(load_object('{"values":[1,1.5,true]}'), {"values": [1, 1.5, True]})
        for data, reason in (
            ('{"member":{"a":"first","a":"second"}}', "Duplicate JSON key"),
            ('{"number":NaN}', "Non-finite JSON number"),
            ('{"number":1e1000}', "Non-finite JSON number"),
            ('["not","an","object"]', "Expected a JSON object"),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                load_object(data)

    def test_comparison_preserves_json_types_and_array_order(self):
        original = {"enabled": True, "counts": [1, 2]}
        self.assertTrue(same_record({"counts": [1, 2], "enabled": True}, original))
        self.assertFalse(same_record({"enabled": 1, "counts": [1, 2]}, original))
        self.assertFalse(same_record({"enabled": True, "counts": [1.0, 2]}, original))
        self.assertFalse(same_record({"enabled": True, "counts": [2, 1]}, original))
