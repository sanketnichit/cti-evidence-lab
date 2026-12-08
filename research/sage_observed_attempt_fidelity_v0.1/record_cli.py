"""Run the unmodified SAGE CLI with a fixed IANA snapshot and optional recording."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

from capture_export import serialize_attempts, verify_lock


def normalize(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        if all(isinstance(key, (int, str)) for key in value):
            return {str(key): normalize(item) for key, item in value.items()}
        return [[normalize(key), normalize(item)] for key, item in value.items()]
    if isinstance(value, (tuple, list)):
        return [normalize(item) for item in value]
    if isinstance(value, set):
        return [normalize(item) for item in sorted(value, key=repr)]
    if hasattr(value, "tolist"):
        return normalize(value.tolist())
    if hasattr(value, "item"):
        return normalize(value.item())
    return value


def write_json(path, value):
    with path.open("x", encoding="utf-8") as log:
        json.dump(normalize(value), log, indent=2, sort_keys=True)
        log.write("\n")


def main(args):
    verify_lock()
    iana = args.iana.read_bytes()
    digest = hashlib.sha256(iana).hexdigest()
    if digest != args.iana_sha256:
        raise ValueError("IANA snapshot fails digest check")

    sage = args.source.resolve() / "sage.py"
    sys.path.insert(0, str(sage.parent))

    import requests
    import model_learning
    import ag_generation

    iana_url = "https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.csv"

    def fixed_iana(url, *unused_args, **unused_kwargs):
        if url != iana_url:
            raise ValueError("Unexpected network lookup in the offline run")
        response = requests.Response()
        response.status_code = 200
        response._content = iana
        response.url = url
        return response

    requests.get = fixed_iana
    original_run = subprocess.run
    original_learner = model_learning.flexfringe
    original_attempts = ag_generation._get_attack_attempts
    captured = []

    def record_run(command, *pos, **kwargs):
        result = original_run(command, *pos, **kwargs)
        if isinstance(command, list) and command[0] == "FlexFringe/flexfringe":
            write_json(Path("learner-execution.json"), {"argv": command, "exit": result.returncode})
            for existing in Path(".").glob("graph.txt.ff.final*.json"):
                shutil.copyfile(existing, existing.name + ".before-sage-json-cleanup")
            result.check_returncode()
        return result

    def configure(*pos, **kwargs):
        if args.profile == "paper":
            kwargs.update(state_count="5", symbol_count="5")
        return original_learner(*pos, **kwargs)

    def capture(states, victim, objective, main_states):
        attempts, variants = original_attempts(states, victim, objective, main_states)
        captured.append({
            "victim": victim, "objective": objective,
            "variants": sorted(ag_generation._translate(node) for node in variants),
            "attempts": serialize_attempts(attempts, ag_generation._translate),
            "file": "graph.txt-attack-graph-for-victim-" + victim + "-" +
                    objective.translate(str.maketrans("", "", "|_-()")) + ".dot",
        })
        return attempts, variants

    model_learning.flexfringe = configure
    subprocess.run = record_run
    if args.capture:
        ag_generation._get_attack_attempts = capture
    sys.argv = [str(sage), str(args.alerts.resolve()), "graph", "-t", "1.0", "-w", "150",
                "--dataset", "other", "--keep-files"]
    try:
        state = runpy.run_path(str(sage), run_name="__main__")
    finally:
        if args.capture:
            write_json(Path("attempts.json"), captured)
    if args.capture:
        write_json(Path("intermediates.json"), {
            key: state[key] for key in ("team_labels", "team_start_times", "team_episodes",
                                        "episode_subsequences", "state_sequences", "severe_sinks")
        })
    if not list(Path("graphAGs").glob("*.dot")):
        raise ValueError("No native DOT graphs were emitted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("alerts", type=Path)
    parser.add_argument("iana", type=Path)
    parser.add_argument("iana_sha256")
    parser.add_argument("profile", choices=("implementation", "paper"))
    parser.add_argument("--capture", action="store_true")
    main(parser.parse_args())
