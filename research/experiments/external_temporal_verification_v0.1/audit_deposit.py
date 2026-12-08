"""Direct XML and transitive-closure audit for the pinned ChronoCTI deposit."""

import argparse
from collections import Counter
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ARCHIVE = "74ac4d12aa723887225b7815f90c8aae87d8ef1a43edbfd435ca8a54e9dc8237"
ROOT = "ChronoCTI-main/"
GRAPH_DIR = ROOT + "input and outputs/"
SEED = "CTI-EXT-TEMPORAL-2026-12-07"


def topology(nodes, pairs):
    pairs = set(pairs)
    reachable = {v: set() for v in nodes}
    for u, v in pairs:
        reachable[u].add(v)
    for middle in sorted(nodes):
        for start in nodes:
            if middle in reachable[start]:
                reachable[start].update(reachable[middle])
    remaining = set(nodes)
    groups = []
    while remaining:
        pivot = min(remaining)
        component = sorted({pivot} | {v for v in remaining
                                      if v in reachable[pivot] and pivot in reachable[v]})
        remaining.difference_update(component)
        groups.append(component)
    return {
        "sccs": groups,
        "cyclic_sccs": [c for c in groups if c[0] in reachable[c[0]]],
        "self_loops": sorted(u for u, v in pairs if u == v),
        "reciprocal_pairs": [[u, v] for u, v in sorted(pairs) if u < v and (v, u) in pairs],
    }


def read_graph(data):
    root = ET.fromstring(data)
    graph = root.find("{*}graph")
    if graph is None or graph.get("defaultedgetype") != "directed":
        raise ValueError("Expected directed GEXF")
    nodes = {n.attrib["id"] for n in graph.findall("{*}nodes/{*}node")}
    relation = next(a.attrib["id"] for a in graph.findall("{*}attributes/{*}attribute")
                    if a.attrib["title"] == "edgeType")
    edges = []
    for edge in graph.findall("{*}edges/{*}edge"):
        kind = next(a.attrib["value"] for a in edge.findall("{*}attvalues/{*}attvalue")
                    if a.attrib["for"] == relation)
        u, v = edge.attrib["source"], edge.attrib["target"]
        if u not in nodes or v not in nodes:
            raise ValueError("Unknown edge endpoint")
        edges.append((u, v, kind, edge.attrib["id"]))
    if len({edge[3] for edge in edges}) != len(edges):
        raise ValueError("Duplicate native edge ID")
    return nodes, edges


def shortest_cycle(pairs):
    from collections import deque

    outgoing = {}
    for a, b in sorted(set(pairs)):
        outgoing.setdefault(a, []).append(b)
    cycles = []
    for first in sorted(outgoing):
        queue = deque([(first,)])
        visited = {first}
        while queue:
            path = queue.popleft()
            for end in outgoing.get(path[-1], ()):
                if end == first:
                    cycles.append(path + (first,))
                    queue.clear()
                    break
                if end not in visited:
                    visited.add(end)
                    queue.append(path + (end,))
    if not cycles:
        raise ValueError("No cycle")
    return min(cycles, key=lambda c: (len(c), c))


def workbooks(archive):
    import openpyxl

    def values(member):
        workbook = openpyxl.load_workbook(BytesIO(archive.read(member)), read_only=True,
                                          data_only=True)
        try:
            return list(workbook.active.values)[1:]
        finally:
            workbook.close()

    links = {str(r[0]): str(r[1]) for r in values(GRAPH_DIR + "links.xlsx") if r[0] and r[1]}
    registry = openpyxl.load_workbook(BytesIO(archive.read(
        ROOT + "Datasets/Dataset/CTI Reports/links.xlsx")), read_only=True, data_only=True)
    publisher_urls = {}
    try:
        for sheet, prefix in [("Sheet1", "r-"), ("dfirreport", "r-dfir-")]:
            for uid, url, *_ in list(registry[sheet].values)[1:]:
                if type(uid) is int and isinstance(url, str):
                    publisher_urls[prefix + str(uid)] = url
    finally:
        registry.close()
    labels = values(ROOT + "temporal-learner-code/temporal_relation_dataset.xlsx")
    annotated = {}
    masks = {}
    for row in labels:
        report, source, target, relation, _, mask = row[:6]
        if isinstance(report, str) and mask in ("train", "test", "eval"):
            masks.setdefault(mask, set()).add(report)
        if isinstance(report, str) and all(isinstance(x, str) for x in (source, target, relation)):
            annotated.setdefault(report, set()).add((source.split(":", 1)[0], target.split(":", 1)[0], relation))
    return links, publisher_urls, annotated, masks


def audit(archive):
    links, publisher_urls, annotations, masks = workbooks(archive)
    reports = {}
    for path in sorted(n for n in archive.namelist() if n.startswith(GRAPH_DIR) and n.endswith(".gexf")):
        identifier = Path(path).stem.removesuffix("_graph")
        data = archive.read(path)
        nodes, edges = read_graph(data)
        triples = {(u, v, relation) for u, v, relation, _ in edges}
        counts = Counter((u, v, relation) for u, v, relation, _ in edges)
        next_edges = sorted(e for e in edges if e[2] == "NEXT")
        next_pairs = [(u, v) for u, v, _, _ in next_edges]
        findings = topology(nodes, next_pairs)
        reciprocal = findings["reciprocal_pairs"]
        if reciprocal:
            a, b = reciprocal[0]
            sample = [[a, b], [b, a]]
        elif findings["cyclic_sccs"]:
            cycle = shortest_cycle(next_pairs)
            sample = list(zip(cycle, cycle[1:]))
        else:
            sample = [list(next_pairs[0])] if next_pairs else []
        native = annotations.get(identifier, set())
        reports[identifier] = {
            "member": path, "sha256": sha256(data).hexdigest(), "viewer_url": links[identifier],
            "publisher_url": publisher_urls.get(identifier),
            "nodes": len(nodes), "edges": len(edges),
            "edge_types": dict(Counter(e[2] for e in edges)),
            "parallel_same_type_excess": sum(n - 1 for n in counts.values()),
            "self_loop_count": sum(u == v for u, v, _, _ in edges),
            "next": findings, "all_relations": topology(nodes, [(u, v) for u, v, _, _ in edges]),
            "annotation_overlap": len(triples & native), "unique_native_edges": len(triples),
            "unique_workbook_edges": len(native), "sample_edges": sample,
        }
    if reports.keys() != links.keys():
        raise ValueError("Output links and GEXF IDs differ")
    strata = [[r for r, g in reports.items() if bool(g["next"]["cyclic_sccs"]) == cyclic]
              for cyclic in (True, False)]
    sample_ids = [min(group, key=lambda r: sha256(f"{SEED}|{r}".encode()).hexdigest())
                  for group in strata]
    missing = sorted(masks.get("eval", set()) - reports.keys())
    return {
        "reports": reports, "sample_ids": sample_ids,
        "workbook_splits": {mask: sorted(ids) for mask, ids in sorted(masks.items())},
        "eval_missing_from_outputs": missing,
        "missing_publisher_urls": {r: publisher_urls.get(r) for r in missing},
        "missing_workbook_edge_counts": {r: len(annotations.get(r, set())) for r in missing},
        "outputs_outside_eval": sorted(reports.keys() - masks.get("eval", set())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != ARCHIVE:
            raise ValueError("Unexpected Figshare ZIP")
    with ZipFile(args.archive) as archive:
        result = audit(archive)
    if args.previous:
        previous = {row["member"]: row for row in json.loads(args.previous.read_text())}
        assert set(previous) == {r["member"] for r in result["reports"].values()}
        for row in result["reports"].values():
            prior = previous[row["member"]]
            fields = ("sha256", "nodes", "edges", "edge_types", "self_loop_count", "parallel_same_type_excess")
            assert all(row[k] == prior[k] for k in fields)
            assert bool(row["next"]["cyclic_sccs"]) == bool(prior["one_next_cycle"])
        result["previous_cross_check"] = "all 18 graphs agree"
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
