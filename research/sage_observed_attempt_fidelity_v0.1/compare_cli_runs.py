"""Check hook transparency and compare the two synthetic learner configurations."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil

from verify_attempts import audit


def raw_graphs(path):
    return {p.name: p.read_bytes() for p in (path / "graphAGs").glob("*.dot")}


def collect(root):
    profiles = {}
    shaped = root / "verification-input"
    shaped.mkdir()
    raw_traces = {}
    for profile in ("implementation", "paper"):
        control = root / f"{profile}-control"
        captured = root / f"{profile}-capture"
        native = raw_graphs(control)
        observed = raw_graphs(captured)
        if not native or native != observed:
            raise ValueError(f"{profile}: audit hook and control DOT differ or are empty")
        scope = shaped / profile
        scope.mkdir()
        shutil.copytree(captured / "graphAGs", scope / "observed")
        shutil.copyfile(captured / "attempts.json", scope / "attempts.json")
        model = captured / "graph.txt.ff.final.json"
        traces = captured / "graph.txt"
        raw_traces[profile] = traces.read_bytes()
        profiles[profile] = {
            "control_dot_equal": True,
            "native_dot_files": len(observed),
            "dot_sha256": {path: hashlib.sha256(data).hexdigest() for path, data in observed.items()},
            "model_sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
            "model_summary": {key: len(value) for key, value in json.loads(model.read_text()).items()
                              if isinstance(value, (list, dict))},
            "native_learner": json.loads((captured / "learner-execution.json").read_text()),
            "run_wall_seconds": json.loads((control / "execution.json").read_text())["wall_seconds"],
        }
    if len(set(raw_traces.values())) != 1:
        raise ValueError("Threshold experiment was given different training traces")
    study = audit(shaped)
    for name, profile in profiles.items():
        profile["queries_by_mode"] = dict(Counter(
            {mode: sum(g["metrics"].get(mode, {}).get("selected", 0)
                       for g in study["graphs"] if g["capture"] == name and "metrics" in g)
             for mode in ("contiguous", "subsequence")}))
    return {"classification": "synthetic alert CLI replay", "trace_bytes_equal": True,
            "trace_sha256": hashlib.sha256(next(iter(raw_traces.values()))).hexdigest(),
            "profiles": profiles, **study}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    result = collect(args.run)
    with args.results.open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2, sort_keys=True)
        file.write("\n")
