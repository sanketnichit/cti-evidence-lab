"""Isolate upstream graph-building functions on constructed semantic-role records."""

import argparse
import ast
from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace

from graphviz import Digraph


REVISION = "f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438"


def upstream_functions(checkout, filename, selected, namespace):
    source = subprocess.check_output(["git", "show", "HEAD:" + filename], cwd=checkout)
    tree = ast.parse(source, filename=filename)
    tree.body = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name in selected]
    if len(tree.body) != len(selected):
        raise ValueError(f"Missing upstream functions in {filename}")
    exec(compile(tree, filename, "exec"), namespace)


def controlled_ioc(text):
    # Deliberately fixed recognizer for this component test.
    return ["document.txt"] if "document.txt" in text else []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.checkout)
    if revision.decode().strip() != REVISION:
        raise ValueError("Unexpected EXTRACTOR revision")
    args.output.mkdir(parents=True, exist_ok=True)
    Digraph.view = Digraph.save
    fixture = [
        ["ARG0: first actor", "V: write", "ARG1: document.txt"],
        ["ARG0: first actor", "V: write", "ARG1: document.txt"],
        ["ARG0: second actor", "V: send", "ARG1: external service"],
        ["ARG0: second actor", "V: send", "ARG1: external service"],
    ]
    env = {
        "re": re, "Digraph": Digraph, "fpath": None,
        "load_lists": lambda _: {"APPs-PROCESS": "'known process'"},
        "iocs": SimpleNamespace(list_of_iocs=controlled_ioc),
        "main": SimpleNamespace(args=SimpleNamespace()),
        "path": None, "load_patterns": lambda _: {"Registry": r"^REGISTRY"},
    }
    upstream_functions(
        args.checkout, "role_generator.py",
        {"group_partials", "process_convert", "astriks", "triplet_builder"}, env
    )
    upstream_functions(
        args.checkout, "graph_generator.py",
        {"rm_duplictes", "is_house", "graph_builder"}, env
    )
    records = []
    for abstraction, dedup in itertools.product((False, True), repeat=2):
        prepared = deepcopy(fixture)
        if abstraction:
            prepared = env["astriks"](prepared)
        triples = env["triplet_builder"](prepared)
        if dedup:
            triples = env["rm_duplictes"](triples)
        stem = args.output.resolve() / f"constructed-a{int(abstraction)}-d{int(dedup)}"
        env["main"].args.gname = str(stem)
        env["graph_builder"](triples)
        dot = stem.with_suffix(".dot")
        lines = dot.read_text(encoding="utf-8").splitlines()
        records.append({
            "abstraction": abstraction, "dedup": dedup, "triples": len(triples),
            "dot": dot.name, "sha256": hashlib.sha256(dot.read_bytes()).hexdigest(),
            "edge_statements": sum(" -> " in line for line in lines),
        })
    fault = [["ARG0: incomplete"]] * 5 + deepcopy(fixture[:1])
    env["main"].args.gname = str(args.output.resolve() / "malformed-control")
    try:
        env["graph_builder"](fault)
    except IndexError as error:
        fault_result = f"{type(error).__name__}: {error}"
    else:
        fault_result = "no error"
    assert [row["triples"] for row in records] == [4, 3, 4, 3]
    assert [row["edge_statements"] for row in records] == [4, 3, 4, 3]
    assert fault_result.startswith("IndexError:")
    (args.output / "component-results.json").write_text(
        json.dumps({"scope": "constructed component probe", "revision": REVISION,
                    "matrix": records, "short_triple_control": fault_result}, indent=2) + "\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
