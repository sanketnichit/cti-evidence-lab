"""Run the frozen synthetic CLI trial and retain separately logged controls."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from capture_export import verify_files, verify_lock


ROOT = Path(__file__).resolve().parent
IANA_SHA256 = "c4347af15b8942eb52d0ae8a4fb9eb337c309fe8c2d73ddab266051d4ee4fb4c"


def main(args):
    verify_lock()
    source, alerts, iana, learner, output = (
        p.resolve() for p in (args.source, args.alerts, args.iana, args.learner, args.output)
    )
    verify_files("SAGE_SOURCE_SHA256SUMS.txt", source)
    if hashlib.sha256(iana.read_bytes()).hexdigest() != IANA_SHA256:
        raise ValueError("Wrong IANA snapshot")
    with (ROOT / "DATASET_MANIFEST.json").open(encoding="utf-8") as log:
        expected = json.load(log)["synthetic_alerts"]["sha256"]
    actual = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in alerts.glob("*.json")}
    if actual != expected:
        raise ValueError("Alert files differ from the frozen synthetic CLI cohort")
    output.mkdir()
    codes = {}
    for profile in ("implementation", "paper"):
        for record in ("control", "capture"):
            name = f"{profile}-{record}"
            if args.only is not None and args.only != name:
                continue
            directory = output / name
            (directory / "FlexFringe" / "ini").mkdir(parents=True)
            target = directory / "FlexFringe" / ("flexfringe.exe" if os.name == "nt" else "flexfringe")
            shutil.copy2(learner, target)
            shutil.copyfile(source / "spdfa-config.ini", target.parent / "ini" / "spdfa-config.ini")
            command = [sys.executable, str(ROOT / "run_guarded.py"), str(directory), "90",
                       str(128 * 1024**2), sys.executable, str(ROOT / "record_cli.py"),
                       str(source), str(alerts), str(iana), IANA_SHA256, profile]
            if record == "capture":
                command.append("--capture")
            codes[name] = subprocess.run(command, check=False).returncode
    (output / "profiles-exit.json").write_text(json.dumps(codes, indent=2) + "\n", encoding="utf-8")
    return 0 if codes and all(code == 0 for code in codes.values()) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("alerts", type=Path)
    parser.add_argument("iana", type=Path)
    parser.add_argument("learner", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=("implementation-control", "implementation-capture",
                                           "paper-control", "paper-capture"))
    raise SystemExit(main(parser.parse_args()))
