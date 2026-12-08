"""Check bounded strict feasibility of native NEXT edges, with explicit slot assumptions."""

import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
from zipfile import ZipFile

from audit_deposit import ARCHIVE, GRAPH_DIR, read_graph


def verify_assignment(nodes, edges, copies, witness):
    slots = {v: range(copies) for v in nodes}
    timetable = witness["times"]
    if set(timetable) != nodes or any(len(ts) != copies for ts in timetable.values()):
        raise ValueError("Timetable has the wrong slot domain")
    if any(type(t) is not int or not 0 <= t < copies * len(nodes)
           for ts in timetable.values() for t in ts):
        raise ValueError("Timetable violates the declared bound")
    assignment = witness["bindings"]
    if {e[2] for e in edges} != assignment.keys():
        raise ValueError("Wrong edge IDs")
    for u, v, edge_id in edges:
        a, b = assignment[edge_id]
        if any(type(x) is not int for x in (a, b)) or a not in slots[u] or b not in slots[v]:
            raise ValueError("Binding uses an invalid slot")
        if timetable[u][a] >= timetable[v][b]:
            raise ValueError("Binding violates strict precedence")


def realize(nodes, edges, copies):
    import z3

    if copies not in (1, 2):
        raise ValueError("Use the one- or two-slot protocol")
    ordered = sorted(nodes)
    index = {(v, slot): i * copies + slot for i, v in enumerate(ordered) for slot in range(copies)}
    times = z3.Array("times", z3.IntSort(), z3.IntSort())
    s = z3.Solver()
    s.set(timeout=3000)
    for i in index.values():
        s.add(times[i] >= 0, times[i] < len(index))
    variables = {}
    for i, (u, v, edge_id) in enumerate(edges):
        variables[edge_id] = a, b = z3.Ints(f"from_{i} to_{i}")
        s.add(a >= 0, a < copies, b >= 0, b < copies)
        s.add(times[index[u, 0] + a] < times[index[v, 0] + b])
    status = s.check()
    witness = None
    if status == z3.sat:
        m = s.model()
        witness = {
            "times": {v: [m.eval(times[index[v, i]], model_completion=True).as_long()
                          for i in range(copies)] for v in ordered},
            "bindings": {e: [m.eval(v, model_completion=True).as_long() for v in binding]
                         for e, binding in variables.items()},
        }
        verify_assignment(nodes, edges, copies, witness)
    return {"status": str(status), "witness": witness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != ARCHIVE:
            raise ValueError("Expected pinned ChronoCTI archive")
    rows = []
    with ZipFile(args.archive) as archive:
        for member in sorted(n for n in archive.namelist()
                             if n.startswith(GRAPH_DIR) and n.endswith(".gexf")):
            data = archive.read(member)
            nodes, raw_edges = read_graph(data)
            next_edges = [(u, v, edge_id) for u, v, label, edge_id in raw_edges if label == "NEXT"]
            rows.append({"member": member, "source_sha256": sha256(data).hexdigest(),
                         "one_slot": realize(nodes, next_edges, 1),
                         "two_slots": realize(nodes, next_edges, 2)})
    args.output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
