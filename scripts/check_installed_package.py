"""Smoke-test a wheel in a fresh environment outside the project checkout."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import venv


def check(wheel):
    wheel = wheel.resolve(strict=True)
    with TemporaryDirectory(prefix="cti-installed-") as temp:
        root = Path(temp)
        environment = root / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        bin_dir = environment / ("Scripts" if os.name == "nt" else "bin")
        extension = ".exe" if os.name == "nt" else ""
        python = bin_dir / f"python{extension}"
        cli = bin_dir / f"cti-lab{extension}"
        variables = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        variables["PYTHONUTF8"] = "1"

        def run(*command):
            return subprocess.check_output(command, cwd=root, env=variables, encoding="utf-8", timeout=60)

        run(python, "-m", "pip", "install", "--no-index", "--no-deps", "--quiet", str(wheel))
        run(python, "-I", "-c", "from src.sequence_investigation import investigate")
        installed_version = run(python, "-I", "-c",
                                'from importlib.metadata import version; print(version("cti-evidence-lab"))')
        if run(cli, "--version") != installed_version:
            raise ValueError("The command version differs from the installed package metadata")
        run(cli, "query", "--help")
        graph = root / "local record.json"
        record = {
            "mappings": {"u": ["A"], "v": ["B"], "w": ["C"]},
            "relations": [
                {"relation_id": "E1", "source_event": "u", "target_event": "v", "relation": "BEFORE"},
                {"relation_id": "E2", "source_event": "v", "target_event": "w", "relation": "BEFORE"},
            ],
        }
        cases = [(["B"], ("A", "B", "C"), "SUPPORTED"),
                 (["B"], ("C", "B", "A"), "NOT_SUPPORTED"),
                 ([], ("A", "B", "C"), "UNRESOLVED_MAPPING")]
        for middle_labels, query, expected in cases:
            record["mappings"]["v"] = middle_labels
            graph.write_text(json.dumps(record), encoding="utf-8")
            answer = json.loads(run(cli, "query", "--input", str(graph), "--query", *query))
            if answer["status"] != expected:
                raise ValueError(f"Unexpected status for query {query}: {answer['status']}")
        print(f"Verified installed import, version and query results for {wheel.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", nargs="+", type=Path)
    for artifact in parser.parse_args().wheel:
        check(artifact)
