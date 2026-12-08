"""Inspect ChronoCTI v3's published GEXF graphs without running its models."""

import argparse
from collections import Counter
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.external_graphs import from_chronocti_gexf

DOI = "https://doi.org/10.6084/m9.figshare.26039518.v3"
ARCHIVE_SHA256 = "74ac4d12aa723887225b7815f90c8aae87d8ef1a43edbfd435ca8a54e9dc8237"


def summarize(graph):
    edge_types = Counter()
    arcs = Counter()
    definitions = {
        field["id"]: field["title"]
        for group in graph["graph_attributes"]["attribute_definitions"]
        if group["scope"]["class"] == "edge"
        for field in group["fields"]
    }
    for edge in graph["edges"]:
        fields = {
            definitions[v["for"]]: v["value"] for v in edge["native"]["attvalues"]
        }
        kind = fields["edgeType"]
        edge_types[kind] += 1
        arcs[edge["source"], edge["target"], kind] += 1
    next_order = TopologicalSorter()
    for source, target, kind in sorted(arcs):
        if kind == "NEXT":
            next_order.add(target, source)
    cycle = None
    try:
        list(next_order.static_order())
    except CycleError as error:
        cycle = error.args[1]
    return {
        "nodes": len(graph["nodes"]), "edges": len(graph["edges"]),
        "edge_types": dict(edge_types),
        "self_loop_count": sum(n for (s, t, _), n in arcs.items() if s == t),
        "parallel_same_type_excess": sum(n - 1 for n in arcs.values()),
        "one_next_cycle": cycle,
        "occurrence_alignment": graph["occurrence_alignment"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as stream:
        archive_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    if archive_sha != ARCHIVE_SHA256:
        raise ValueError("Unexpected Figshare v3 archive checksum")
    args.output.mkdir(parents=True, exist_ok=True)
    graphs = args.output / "graphs"
    graphs.mkdir(exist_ok=True)
    summaries = []
    with ZipFile(args.archive) as archive:
        names = sorted(n for n in archive.namelist()
                       if n.startswith("ChronoCTI-main/input and outputs/") and n.endswith(".gexf"))
        for name in names:
            data = archive.read(name)
            provenance = {
                "source": DOI, "revision": "3", "locator": name,
                "sha256": hashlib.sha256(data).hexdigest(), "archive_sha256": archive_sha,
            }
            graph = from_chronocti_gexf(data, provenance=provenance)
            target = graphs / f"{Path(name).stem}.json"
            target.write_text(json.dumps(graph, indent=2) + "\n", encoding="utf-8")
            summaries.append({"member": name, "sha256": provenance["sha256"], **summarize(graph)})
    (args.output / "graph-audit.json").write_text(
        json.dumps(summaries, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Audited {len(summaries)} published graphs.")


if __name__ == "__main__":
    main()
