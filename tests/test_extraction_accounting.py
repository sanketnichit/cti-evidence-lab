import unittest

from examples.extraction_accounting import summarize


class ExtractionAccountingTests(unittest.TestCase):
    def test_filtered_claims_and_unscored_reports_keep_their_denominators(self):
        evaluation = {
            "prediction_validation": {
                "actions_submitted": 3, "actions_retained": 3,
                "mappings_submitted": 3, "mappings_retained": 3,
                "relations_submitted": 3, "relations_retained": 2,
            },
            "scores": {
                "actions": {"matched": 3, "predicted": 3, "reference": 3},
                "mappings": {"matched": 3, "predicted": 3, "reference": 3},
                "before": {"matched": 2, "predicted": 2, "reference": 2},
            },
        }
        reports = [{"report_id": "s1", "outcome": "scored", "evaluation": evaluation},
                   {"report_id": "s2", "outcome": "timeout"},
                   {"report_id": "s3", "outcome": "reference_unavailable"},
                   {"report_id": "s4", "outcome": "rejected"}]
        frame = ["s1", "s2", "s3", "s4"]
        report = summarize(reports, frame)
        self.assertEqual(report["scored_report_fraction"], 0.25)
        self.assertEqual(report["report_outcomes"]["reference_unavailable"], 1)
        ordering = report["claims_on_scored_reports"]["before"]
        self.assertEqual(ordering["matched_per_retained"], 1.0)
        self.assertEqual(ordering["matched_per_submitted"], 2 / 3)
        self.assertEqual(ordering["unretained"], 1)
        with self.assertRaisesRegex(ValueError, "distinct"):
            summarize([reports[0], reports[0]], frame)
        with self.assertRaisesRegex(ValueError, "do not cover the frozen set"):
            summarize(reports[:-1], frame)
        evaluation["scores"]["before"]["predicted"] = 3
        with self.assertRaisesRegex(ValueError, "Inconsistent before"):
            summarize(reports, frame)
        missing = summarize([reports[2]], ["s3"])
        self.assertIsNone(missing["claims_on_scored_reports"]["before"]["matched_per_submitted"])
