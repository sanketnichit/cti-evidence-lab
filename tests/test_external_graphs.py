from hashlib import sha256
import unittest

from src.external_graphs import SCHEMA, adapt_graph, from_chronocti_gexf, from_extractor_dot_json


PROVENANCE = {
    "source": "constructed test fixture",
    "revision": "fixture-v1",
    "locator": "graph.dot",
    "sha256": "0" * 64,
}


class ExternalGraphTests(unittest.TestCase):
    def test_system_path_keeps_direction_types_and_parallel_edges(self):
        dot_json = {
            "directed": True,
            "_subgraph_cnt": 0,
            "objects": [
                {"_gvid": 0, "name": "*", "node_type": "Process"},
                {"_gvid": 2, "name": "file"},
                {"_gvid": 9, "name": "socket"},
            ],
            "edges": [
                {"_gvid": 0, "tail": 2, "head": 0, "label": "1: read"},
                {"_gvid": 3, "tail": 2, "head": 0, "label": "1: read"},
                {"_gvid": 4, "tail": 0, "head": 9, "label": "2: send"},
            ],
        }
        graph = from_extractor_dot_json(dot_json, provenance=PROVENANCE)
        self.assertEqual(graph["schema"], SCHEMA)
        self.assertEqual(graph["provenance"], PROVENANCE)
        self.assertEqual(graph["evidence_scope"], "artifact_only")
        self.assertEqual(graph["occurrence_alignment"], "unresolved")
        self.assertEqual(graph["nodes"][0]["native"]["attributes"]["name"], "*")
        self.assertEqual(
            [(e["id"], e["source"], e["target"]) for e in graph["edges"]],
            [("0", "2", "0"), ("3", "2", "0"), ("4", "0", "9")],
        )
        self.assertEqual(
            [e["native"]["attributes"] for e in graph["edges"]], dot_json["edges"]
        )
        self.assertTrue(all(e["kind"] == "entity_interaction" for e in graph["edges"]))

    def test_technique_relation_retains_uncertainty_without_occurrence(self):
        nodes = [{"id": "T1001"}, {"id": "T1003"}]
        edge = {
            "id": "row-2", "source": "T1001", "target": "T1003",
            "label": "NEXT", "adjudication": "disputed", "sentence": None,
        }
        result = adapt_graph(
            semantics="chronocti-technique", provenance=PROVENANCE, nodes=nodes, edges=[edge]
        )
        self.assertEqual(result["nodes"][0]["kind"], "attack_technique")
        self.assertEqual(result["edges"][0]["kind"], "technique_temporal_relation")
        self.assertEqual(result["edges"][0]["native"], edge)
        self.assertEqual(result["occurrence_alignment"], "unresolved")
        edge["adjudication"] = "changed"
        self.assertEqual(result["edges"][0]["native"]["adjudication"], "disputed")

    def test_rejects_invalid_structure_and_provenance(self):
        for graph in (
            {"directed": False},
            {"directed": True, "_subgraph_cnt": 1},
            {"directed": True, "objects": [{"_gvid": 1}, {"_gvid": 1}]},
            {"directed": True, "edges": [{"_gvid": 0, "tail": 0, "head": 1}]},
        ):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                from_extractor_dot_json(graph, provenance=PROVENANCE)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            from_extractor_dot_json(
                {"directed": True}, provenance={**PROVENANCE, "sha256": "unknown"}
            )

    def test_static_chronocti_gexf_keeps_native_edge_fields(self):
        source = b"""
        <gexf xmlns="http://www.gexf.net/1.2draft">
          <graph mode="static" defaultedgetype="directed">
            <attributes class="edge"><attribute id="0" title="edgeType" type="string"/></attributes>
            <nodes><node id="T1001"/><node id="T1003"/></nodes>
            <edges><edge id="12" source="T1003" target="T1001">
              <attvalues><attvalue for="0" value="NEXT"/></attvalues>
            </edge></edges>
          </graph>
        </gexf>"""
        provenance = {**PROVENANCE, "sha256": sha256(source).hexdigest()}
        graph = from_chronocti_gexf(source, provenance=provenance)
        edge = graph["edges"][0]
        self.assertEqual((edge["id"], edge["source"], edge["target"]), ("12", "T1003", "T1001"))
        self.assertEqual(edge["native"]["attvalues"], [{"for": "0", "value": "NEXT"}])
        self.assertEqual(graph["occurrence_alignment"], "unresolved")
        with self.assertRaisesRegex(ValueError, "provenance SHA-256"):
            from_chronocti_gexf(source, provenance=PROVENANCE)
        undirected = source.replace(b'defaultedgetype="directed"', b'defaultedgetype="undirected"')
        provenance["sha256"] = sha256(undirected).hexdigest()
        with self.assertRaisesRegex(ValueError, "static directed"):
            from_chronocti_gexf(undirected, provenance=provenance)
