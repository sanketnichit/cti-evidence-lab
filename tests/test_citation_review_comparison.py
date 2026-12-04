import json
import unittest
from itertools import combinations

from examples.domain_controller_citation_roles import SUPPORT, run
from scripts.investigate_sequence import load_case
from scripts.review_domain_controller_citations import compare_reviews, form


class CitationReviewComparisonTests(unittest.TestCase):
    def test_assessed_rows_and_replay_are_reported_separately(self):
        case = load_case("domain-controller")

        def review(reviewer):
            record = form(case, reviewer)
            record["prior_exposure"] = "NO"
            for row in record["rows"]:
                row["support_sets"] = SUPPORT[row["id"]]
                row["rationale"] = "Synthetic test judgment."
            return record

        left, right = review("R91"), review("R92")
        left["rows"][0]["support_sets"] = list(reversed(SUPPORT["B1"]))
        left["rows"][1]["support_sets"] = []
        right["rows"][1]["support_sets"] = []
        right["rows"][2]["support_sets"] = None
        raw = [json.dumps(record).encode() for record in (left, right)]

        result = compare_reviews(case, *raw)
        self.assertEqual(result["rows_compared"], 5)
        self.assertEqual(result["both_assessed_rows"], 4)
        self.assertEqual(result["exact_agreement_rows"], 4)
        self.assertEqual(result["right"]["unknown_rows"], ["B3"])
        self.assertEqual(result["right"]["unsupported_rows"], ["B2"])
        self.assertIsNone(result["right"]["query_cuts"])
        self.assertIsNone(result["rows"][2]["exact_agreement"])
        self.assertIsNotNone(result["left"]["query_cuts"])
        self.assertTrue(result["left"]["changed_query_cuts"])
        self.assertIsNone(result["left"]["query_cut_bounds"])

        groups = [frozenset(group) for n in range(1, len(right["rows"][2]["candidates"]) + 1)
                  for group in combinations(right["rows"][2]["candidates"], n)]
        observed = [[] for _ in result["right"]["query_cut_bounds"]["queries"]]
        for n in range(len(groups) + 1):
            for completion in combinations(groups, n):
                if any(a < b for a in completion for b in completion):
                    continue
                cuts = run({**SUPPORT, "B2": [], "B3": completion})
                for sizes, cut in zip(observed, cuts, strict=True):
                    sizes.append(len(cut["minimum_withdrawals"][0]))
        for bounds, sizes in zip(result["right"]["query_cut_bounds"]["queries"], observed, strict=True):
            self.assertEqual(bounds["minimum_withdrawal_size_lower"], min(sizes))
            self.assertEqual(bounds["minimum_withdrawal_size_upper"], max(sizes))
            support_across_completions = "ALL" if min(sizes) else "SOME" if max(sizes) else "NONE"
            self.assertEqual(bounds["completions_with_known_witness"], support_across_completions)

        right["rows"][1]["support_sets"] = SUPPORT["B2"]
        disagree = compare_reviews(case, raw[0], json.dumps(right).encode())
        self.assertEqual(disagree["both_assessed_rows"], 4)
        self.assertEqual(disagree["exact_agreement_rows"], 3)
        self.assertFalse(disagree["rows"][1]["exact_agreement"])
        with self.assertRaisesRegex(ValueError, "distinct"):
            compare_reviews(case, raw[0], raw[0])
        duplicate_key = raw[1].replace(b'"prior_exposure": "NO"', b'"prior_exposure": "YES", "prior_exposure": "NO"')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            compare_reviews(case, raw[0], duplicate_key)
