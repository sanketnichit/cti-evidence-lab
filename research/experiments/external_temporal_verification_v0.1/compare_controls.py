"""Run the frozen small-control comparison on matched explicit-evidence tasks."""

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.occurrence_queries import evaluate, technique_answers, validate
from audit_deposit import topology
from oracle import solve

QUERY = ("A", "B", "C")


def world(labels, edges):
    return {"labels": {node: [label] for node, label in labels.items()}, "before": edges}


def controls():
    abc = {"a": "A", "b": "B", "c": "C"}
    ab, bc = ("a", "b"), ("b", "c")
    chain = world(abc, [ab, bc])
    return [
        ("connected", QUERY, [chain], "supported", "supported"),
        ("disconnected_middle", QUERY,
         [world({**abc, "b2": "B"}, [ab, ("b2", "c")])], "contradicted", "unresolved"),
        ("valid_repetition", ("A", "A", "C"),
         [world({**abc, "b": "A"}, [ab, bc])], "supported", "supported"),
        ("unrelated_cycle", QUERY,
         [world({**abc, "x": "X", "y": "Y", "x2": "X", "y2": "Y"},
                [ab, bc, ("x", "y"), ("y2", "x2")])], "supported", "supported"),
        ("exclusive_profiles", QUERY, [world(abc, [ab]), world(abc, [bc])],
         "contradicted", "unresolved"),
        ("missing_order", QUERY, [world(abc, [ab])], "contradicted", "unresolved"),
        ("reverse_order", QUERY, [world(abc, [("c", "b"), ("b", "a")])],
         "contradicted", "contradicted"),
        ("inconsistent_occurrences", QUERY, [world(abc, [ab, bc, ("c", "a")])],
         "unresolved", "unresolved"),
        ("disagreeing_readings", QUERY, [chain, world(abc, [ab])], "unresolved", "unresolved"),
    ]


def traverse(profiles, query, cycle_aware=False):
    pairs = {(a, b) for world in profiles for u, v in world["before"]
             for a in world["labels"][u] for b in world["labels"][v]}
    if cycle_aware:
        nodes = {node for pair in pairs for node in pair}
        cyclic = [set(c) for c in topology(nodes, pairs)["cyclic_sccs"]]
        pairs = {p for p in pairs if not any(set(p) <= group for group in cyclic)}
    return "supported" if query in technique_answers(pairs) else "unresolved"


def occurrence(profiles, query):
    decisions = set()
    for world in profiles:
        try:
            validate(world["labels"], world["before"])
        except ValueError:
            continue
        answers = evaluate(world["labels"], world["before"])["answers"]
        decisions.add(query in answers["loop_pairs_with_endpoint_join"])
    return {frozenset({True}): "supported", frozenset({False}): "contradicted"}.get(
        frozenset(decisions), "unresolved")


def measure(call, repeats):
    timings = []
    for _ in range(repeats):
        start = perf_counter_ns()
        value = call()
        timings.append(perf_counter_ns() - start)
    tracemalloc.start()
    try:
        call()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return value, {"median_ns": median(timings), "traced_python_peak_bytes": peak}


def run(repeats):
    summaries = {}
    rows = []
    for name, query, profiles, expected, order_expected in controls():
        methods = {
            "ordinary": lambda: traverse(profiles, query),
            "cycle_aware": lambda: traverse(profiles, query, True),
            "occurrence_preserving": lambda: occurrence(profiles, query),
            "formal_explicit": lambda: solve(profiles, query),
        }
        row = {"case": name, "query": query, "profiles": profiles,
               "expected_explicit": expected, "expected_order": order_expected, "methods": {}}
        for method, call in methods.items():
            result, timing = measure(call, repeats)
            status = result["status"] if isinstance(result, dict) else result
            counters = summaries.setdefault(method, Counter())
            counters["decisive"] += status != "unresolved"
            counters["abstentions"] += status == "unresolved"
            counters["false_support"] += status == "supported" and expected == "contradicted"
            counters["asserted_on_unresolved"] += status != "unresolved" and expected == "unresolved"
            counters["missed_support"] += status != "supported" and expected == "supported"
            row["methods"][method] = {"status": status, "measurement": timing}
            if method == "formal_explicit":
                assert status == expected, name
                row["explicit_solver"] = result
        row["bounded_order_solver"] = solve(profiles, query, "order")
        assert row["bounded_order_solver"]["status"] == order_expected, name
        rows.append(row)
    extended = world({"a": "A", "inline": "X", "b": "B", "c": "C"},
                     [("a", "inline"), ("inline", "b"), ("b", "c")])
    direct = occurrence([extended], QUERY)
    inferred_order = solve([extended], QUERY, "order")
    assert direct == "contradicted" and inferred_order["status"] == "supported"
    supplemental = {"case": "transitive_order_without_direct_edge", "profile": extended,
                    "query": QUERY, "direct": direct, "bounded_order": inferred_order}
    return {"repeats": repeats, "summary": summaries, "cases": rows,
            "supplemental_unmatched_task": supplemental}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    args.output.write_text(json.dumps(run(args.repeats), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
