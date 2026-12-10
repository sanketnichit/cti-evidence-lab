"""Regression controls for maintained query and projection entry points."""
import json
import random
import tempfile
import unittest
from pathlib import Path

from src.cli import query_record
from src.projection_metrics import TemporalEdge, _strongly_connected_components, project_report
from src.record_json import MAX_JSON_BYTES, load_object, load_object_file
from src.sequence_investigation import investigate


class BoundedQueryTests(unittest.TestCase):
    def test_exact_counts_and_sample_membership_against_legacy_detail(self):
        rng = random.Random(742)
        nodes = list("abcdefgh")
        for _ in range(40):
            mappings = {n: rng.choice([[], ["A"], ["B"], ["C"], ["A", "B"]]) for n in nodes}
            edges = [
                dict(relation_id=u+v, source_event=u, target_event=v, relation="BEFORE")
                for u in nodes for v in nodes if u < v and rng.randrange(3) == 0
            ]
            domains = {n: ["A", "B"] for n in nodes if not mappings[n]} or None
            query = rng.choice([["A", "B", "C"], ["A", "A", "C"]])
            old = investigate(mappings, edges, query, mapping_domains=domains)
            new = investigate(mappings, edges, query, mapping_domains=domains, diagnostic_limit=2)
            self.assertEqual(old["status"], new["status"])
            for field in ("known_witnesses", "unresolved_witnesses", "domain_excluded_witnesses"):
                members = old.get(field, [])
                self.assertEqual(len(members), new["diagnostics"]["groups"].get(field, {"total": 0})["total"])
                self.assertEqual(len(new.get(field, [])), min(2, len(members)))
                self.assertTrue(all(item in members for item in new.get(field, [])))
            for key in ("loop_pairs", "distinct_pairs"):
                full = old["projection_comparisons"][key]["incompatible_joins"]
                subset = new["projection_comparisons"][key]["incompatible_joins"]
                diagnostics = new["diagnostics"]["groups"][key]
                self.assertEqual(full[:2], subset)
                self.assertEqual(diagnostics, dict(total=len(full), emitted=len(subset), truncated=len(full) > 2))

    def test_no_parent_subtechnique_equivalence_and_explicit_validation(self):
        record = {"mappings": {"a": ["T1021.001"], "b": ["T1059"], "c": ["T1105"]},
                  "relations": [
                      dict(relation_id=u+v, source_event=u, target_event=v, relation="BEFORE")
                      for u, v in ("ab", "bc")
                  ]}
        self.assertEqual(query_record(record, ["T1021", "T1059", "T1105"], attack=True)["status"],
                         "NOT_SUPPORTED")
        self.assertEqual(query_record(record, ["T1021.001", "T1059", "T1105"], attack=True)["status"],
                         "SUPPORTED")
        with self.assertRaisesRegex(ValueError, "ATT&CK"):
            query_record(record, ["A", "B", "C"], attack=True)
        self.assertEqual(query_record(record, ["A", "B", "C"], diagnostic_limit=0)["status"],
                         "NOT_SUPPORTED")

    def test_json_failures_and_quoted_braces(self):
        for data in (b'{"a":', b'{"a":1,"a":2}', b'{"a":1e999}',
                     b'{"a":'+b'['*80+b'0'+b']'*80+b'}'):
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    load_object(data)
        self.assertEqual(load_object(json.dumps({"a": "["*80})), {"a": "["*80})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "oversized.json"
            with path.open("wb") as file:
                file.truncate(MAX_JSON_BYTES+1)
            with self.assertRaisesRegex(ValueError, "exceeds"):
                load_object_file(path)

    def test_large_provenance_record_is_omitted_without_changing_answer(self):
        record = {
            "mappings": dict(a=["A"], b=["B"], c=["C"]),
            "relations": [
                dict(relation_id="r"*70000, source_event="a", target_event="b", relation="BEFORE"),
                dict(relation_id="bc", source_event="b", target_event="c", relation="BEFORE"),
            ],
        }
        answer = query_record(record, ["A", "B", "C"])
        self.assertEqual(answer["status"], "SUPPORTED")
        self.assertEqual(answer["diagnostics"]["groups"]["known_witnesses"],
                         dict(total=1, emitted=0, truncated=True))


class ProjectionMaintenanceTests(unittest.TestCase):
    def test_mixed_orientation_renaming_and_provenance(self):
        edges = [TemporalEdge("before", "a", "b"), TemporalEdge("after", "b", "a", "AFTER"),
                 TemporalEdge("overlap1", "b", "a", "OVERLAP"),
                 TemporalEdge("overlap2", "a", "b", "OVERLAP")]
        result = project_report({"a": ["A", "A"], "b": ["Z"]}, edges)
        renamed = project_report({"a": ["Z"], "b": ["A"]}, edges)
        self.assertEqual(result["counts"], renamed["counts"])
        self.assertEqual(result["counts"]["collision_technique_pairs"], 2)
        self.assertEqual(result["counts"]["label_conflated_technique_pairs"], 1)
        self.assertEqual(result["projection"]["collision_pairs"],
                         {"A -> Z": ["after", "before"], "A -- Z": ["overlap1", "overlap2"]})
        self.assertEqual(renamed["projection"]["collision_pairs"]["Z -> A"], ["after", "before"])

    def test_iterative_scc_on_a_long_chain_cycle_and_isolated_node(self):
        chain = [f"n{i:04}" for i in range(2100)]
        edges = list(zip(chain, chain[1:]))
        self.assertEqual(len(_strongly_connected_components(chain, edges)), len(chain))
        components = _strongly_connected_components(
            [*chain, "isolated"], [*edges, (chain[-1], chain[0])])
        self.assertEqual(set(components), {tuple(chain), ("isolated",)})
