"""Compute every minimum split set directly from the pinned ChronoCTI deposit."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from cycle_branch import optimal_splits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from audit_deposit import ARCHIVE, GRAPH_DIR, read_graph, topology

DEFAULT_ARCHIVE = HERE.parents[3] / "outputs/external-reproduction/ChronoCTI-v3-verified.zip"


def replay(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != ARCHIVE:
            raise ValueError("Expected the SHA-256-pinned ChronoCTI v3 ZIP")
        with ZipFile(source) as archive:
            reports = {}
            members = sorted(name for name in archive.namelist()
                             if name.startswith(GRAPH_DIR) and name.endswith("_graph.gexf"))
            for name in members:
                report_id = Path(name).name.removesuffix("_graph.gexf")
                if report_id in reports:
                    raise ValueError(f"Duplicate report ID: {report_id}")
                vertices, native_edges = read_graph(archive.read(name))
                edges = {(u, v) for u, v, kind, _ in native_edges if kind == "NEXT"}
                solutions = optimal_splits(vertices, edges)
                reports[report_id] = {
                    "vertices": len(vertices),
                    "unique_next_edges": len(edges),
                    "cyclic_components": len(topology(vertices, edges)["cyclic_sccs"]),
                    "minimum_additional_slots": len(solutions[0]),
                    "optimal_split_sets": solutions,
                    "mandatory_split_identities": sorted(set.intersection(*(set(s) for s in solutions))),
                }
    totals = {
        key: sum(report[key] for report in reports.values())
        for key in ("vertices", "unique_next_edges", "cyclic_components", "minimum_additional_slots")
    }
    totals["graphs"] = len(reports)
    return {"archive_sha256": ARCHIVE, "totals": totals, "reports": reports}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    args = parser.parse_args()
    print(json.dumps(replay(args.archive), indent=2))
