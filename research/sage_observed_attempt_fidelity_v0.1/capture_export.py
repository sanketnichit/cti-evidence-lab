"""Run the pinned native exporter on pre-encoded constructed SAGE states."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent


def verify_files(manifest, directory):
    for line in (ROOT / manifest).read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ", 1)
        actual = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Pinned input differs: {name}")


def verify_lock():
    verify_files("PROTOCOL_SHA256SUMS.txt", ROOT)


def serialize_attempts(attempts, translate):
    return {
        team_attacker: [
            [
                {"label": translate(label), "start": stamps[0].isoformat(),
                 "end": stamps[1].isoformat(), "signatures": signs}
                for label, _, _, signs, stamps in attempt
            ]
            for attempt in paths
        ]
        for team_attacker, paths in attempts.items()
    }


def encode(streams):
    epoch = datetime(2020, 1, 1, tzinfo=timezone.utc)
    result = {}
    for scope, rows in streams.items():
        result[scope] = []
        for code, state, start, *ends in rows:
            end = ends[0] if ends else start + 25
            stamps = tuple(epoch + timedelta(milliseconds=offset) for offset in (start, end))
            result[scope].append((start / 1000, end / 1000, code, str(state), "http",
                                  [f"constructed-stage-{code}"], stamps))
    return result


def export(source, output):
    verify_lock()
    source = source.resolve()
    verify_files("SAGE_SOURCE_SHA256SUMS.txt", source)
    output = output.resolve()
    output.mkdir()
    probe = output / ".writable"
    probe.write_bytes(b"")
    probe.unlink()
    sys.path.insert(0, str(source))

    import ag_generation as native

    original = native._get_attack_attempts
    fixture = json.loads((ROOT / "FIXTURES.json").read_text(encoding="utf-8"))
    before = Path.cwd()
    try:
        for name, streams in fixture["streams"].items():
            captured = []

            def capture(states, victim, objective, main):
                attempts, variants = original(states, victim, objective, main)
                captured.append({
                    "victim": victim,
                    "objective": objective,
                    "variants": sorted(native._translate(node) for node in variants),
                    "attempts": serialize_attempts(attempts, native._translate),
                    "file": "graph-attack-graph-for-victim-" + victim + "-" +
                            objective.translate(str.maketrans("", "", "|_-()")) + ".dot",
                })
                return attempts, variants

            case = output / name
            case.mkdir()
            os.chdir(case)
            native._get_attack_attempts = capture
            states = encode(streams)
            native.make_attack_graphs(states, [], "graph", "observed")
            native._get_attack_attempts = original
            native.make_attack_graphs(states, [], "graph", "unhooked")
            observed = {f.name: f.read_bytes() for f in Path("observed").glob("*.dot")}
            compare = {f.name: f.read_bytes() for f in Path("unhooked").glob("*.dot")}
            if observed != compare:
                raise ValueError(f"Hook changed DOT bytes: {name}")
            with open("attempts.json", "w", encoding="utf-8") as log:
                json.dump(captured, log, indent=2, sort_keys=True)
                log.write("\n")
    finally:
        os.chdir(before)
        native._get_attack_attempts = original


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.source, args.output)
