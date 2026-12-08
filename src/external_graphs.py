"""Normalize external graph records without inferring occurrence or time semantics."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import re
from xml.etree import ElementTree


SCHEMA = "cti-evidence-lab/external-graph/0.1"
SEMANTICS = {
    "extractor-system": ("system_entity", "entity_interaction"),
    "chronocti-technique": ("attack_technique", "technique_temporal_relation"),
}


def adapt_graph(*, semantics, provenance, nodes, edges, graph_attributes=None):
    """Bind directed multigraph records to a pinned artifact.

    Each input record supplies its native string ID. Edges also supply source
    and target IDs. All other keys remain native attributes retained verbatim.
    No edge emitted by this adapter is an occurrence-level BEFORE fact.
    """
    if semantics not in SEMANTICS:
        raise ValueError(f"Unknown graph semantics: {semantics!r}")
    node_kind, edge_kind = SEMANTICS[semantics]
    if any(not isinstance(provenance.get(k), str) or not provenance[k].strip()
           for k in ("source", "revision", "locator")):
        raise ValueError("Provenance requires a source, revision and artifact locator")
    if not re.fullmatch(r"[0-9a-f]{64}", str(provenance.get("sha256"))):
        raise ValueError("Provenance requires an artifact SHA-256")

    def copy_records(records, kind):
        result = []
        seen = set()
        for record in records:
            native_id = record.get("id")
            if not isinstance(native_id, str) or not native_id.strip() or native_id in seen:
                raise ValueError(f"Invalid or duplicate {kind} identifier: {native_id!r}")
            seen.add(native_id)
            result.append({"id": native_id, "kind": kind, "native": deepcopy(record)})
        return result, seen

    graph_nodes, node_ids = copy_records(nodes, node_kind)
    graph_edges, _ = copy_records(edges, edge_kind)
    for edge in graph_edges:
        native = edge["native"]
        for endpoint in ("source", "target"):
            value = native.get(endpoint)
            if not isinstance(value, str) or value not in node_ids:
                raise ValueError(f"Unknown {endpoint} on edge {edge['id']!r}")
            edge[endpoint] = value

    return {
        "schema": SCHEMA,
        "semantics": semantics,
        "directed": True,
        "provenance": deepcopy(provenance),
        "evidence_scope": "artifact_only",
        "occurrence_alignment": "unresolved",
        "graph_attributes": deepcopy(graph_attributes),
        "nodes": graph_nodes,
        "edges": graph_edges,
    }


def from_extractor_dot_json(graph, *, provenance):
    """Import Graphviz dot_json for a flat EXTRACTOR digraph.

    Keep Graphviz-assigned IDs and literal labels. The caller retains original
    DOT bytes because Graphviz can consolidate repeated node declarations.
    """
    if graph.get("directed") is not True or graph.get("_subgraph_cnt", 0) != 0:
        raise ValueError("Expected a flat directed Graphviz graph")

    def native_id(value):
        if type(value) is not int or value < 0:
            raise ValueError("Expected a non-negative Graphviz identifier")
        return str(value)

    nodes = [
        {"id": native_id(node.get("_gvid")), "attributes": node}
        for node in graph.get("objects", [])
    ]
    edges = [
        {
            "id": native_id(edge.get("_gvid")),
            "source": native_id(edge.get("tail")),
            "target": native_id(edge.get("head")),
            "attributes": edge,
        }
        for edge in graph.get("edges", [])
    ]
    return adapt_graph(
        semantics="extractor-system",
        provenance=provenance,
        nodes=nodes,
        edges=edges,
        graph_attributes={k: v for k, v in graph.items() if k not in ("objects", "edges")},
    )


def from_chronocti_gexf(data, *, provenance):
    """Import the static directed GEXF 1.2 graphs deposited with ChronoCTI v3."""
    if sha256(data).hexdigest() != provenance.get("sha256"):
        raise ValueError("GEXF bytes differ from the provenance SHA-256")
    namespace = "{http://www.gexf.net/1.2draft}"
    root = ElementTree.fromstring(data)
    graph = root.find(namespace + "graph")
    if (root.tag != namespace + "gexf" or graph is None
            or graph.get("mode") != "static" or graph.get("defaultedgetype") != "directed"):
        raise ValueError("Expected a static directed GEXF 1.2 graph")

    def records(container, tag):
        for element in graph.findall(f"{namespace}{container}/{namespace}{tag}"):
            if tag == "edge" and element.get("type", "directed") != "directed":
                raise ValueError("Unexpected non-directed GEXF edge")
            values = element.findall(f"{namespace}attvalues/{namespace}attvalue")
            yield {**element.attrib, "attvalues": [value.attrib for value in values]}

    return adapt_graph(
        semantics="chronocti-technique",
        provenance=provenance,
        nodes=records("nodes", "node"),
        edges=records("edges", "edge"),
        graph_attributes={
            **graph.attrib,
            "attribute_definitions": [
                {"scope": group.attrib, "fields": [f.attrib for f in group]}
                for group in graph.findall(namespace + "attributes")
            ],
        },
    )
