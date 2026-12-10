"""Independent bounded enumeration and round-trip controls."""
from copy import deepcopy
from itertools import permutations
import json
import unittest

import compare as study


def enumerate_answer(case):
    """Evaluate ordered triples directly from original fixture statements."""
    verdict = "no-witness"
    for first, middle, last in permutations(case["events"], 3):
        triple = first, middle, last
        if [e["technique"] for e in triple] != case["query"]:
            continue
        if len({e["incident"] for e in triple}) != 1:
            continue
        statuses = []
        for a, b in ((first["id"], middle["id"]), (middle["id"], last["id"])):
            forward = {r["kind"] for r in case["edges"] if (r["source"], r["target"]) == (a, b)}
            backward = {r["kind"] for r in case["edges"] if (r["source"], r["target"]) == (b, a)}
            if "before" in forward and "before" not in backward:
                statuses.append("strict")
            elif "before" in forward or (forward | backward) & {"overlap", "unknown"}:
                statuses.append("pending")
            else:
                statuses.append("absent")
        if statuses == ["strict", "strict"]:
            return "supported"
        if "absent" not in statuses:
            verdict = "unresolved"
    return verdict


class EvaluationTests(unittest.TestCase):
    def test_frozen_answers(self):
        for case in study.fixtures():
            with self.subTest(case=case["id"]):
                self.assertEqual(case["expected"], enumerate_answer(case))
                events, edges = study.facts(case)
                self.assertEqual(case["expected"], study.query(events, edges, case["query"])[0])

    def test_profile_round_trips(self):
        for case in study.fixtures():
            original, claims = study.facts(case)
            source = study.narrative(case)
            for view in study.VIEWS:
                if not view.endswith("profile"):
                    continue
                with self.subTest(case=case["id"], view=view):
                    data = study.dump(study.serialize(case, view))
                    bundle = json.loads(data)
                    self.assertEqual(study.dump(bundle), data)
                    events, edges = study.deserialize(bundle, view, study.sha(study.dump(source)))
                    expected = [dict(e, interval=None) for e in original] if view == "stix_profile" else original
                    self.assertEqual(events, expected)
                    self.assertEqual(edges, claims)
                    self.assertEqual(enumerate_answer(dict(case, events=events, edges=edges)), case["expected"])

    def test_equivalent_projected_edges_different_occurrence_answer(self):
        case = next(c for c in study.fixtures() if c["id"] == "split-middle")
        modified = deepcopy(case)
        techniques = {e["id"]: e["technique"] for e in case["events"]}
        pair = modified["edges"][1]
        previous = pair["source"]
        pair["source"] = modified["edges"][0]["target"]
        self.assertEqual(techniques[previous], techniques[pair["source"]])
        self.assertEqual(enumerate_answer(case), "no-witness")
        self.assertEqual(enumerate_answer(modified), "supported")

    def test_digest_mismatch_is_rejected(self):
        case = study.fixtures()[0]
        with self.assertRaises(AssertionError):
            study.deserialize(study.serialize(case, "stix_profile"), "stix_profile", "0" * 64)

    def test_attack_flow_effects_do_not_assert_historical_order(self):
        case = study.fixtures()[0]
        bundle = study.serialize(case, "attack_flow")
        actions = [obj for obj in bundle["objects"] if obj["type"] == "attack-action"]
        for left, right in zip(actions, actions[1:]):
            left["effect_refs"] = [right["id"]]
        _, claims = study.deserialize(bundle, "attack_flow", study.sha(study.dump(study.narrative(case))))
        self.assertEqual(claims, [])


if __name__ == "__main__":
    unittest.main()
