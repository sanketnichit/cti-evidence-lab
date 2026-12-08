"""Run one isolated stage and record its exit, wall time and disk-use samples."""

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time


def measure(root):
    used = 0
    for path in root.rglob("*"):
        try:
            if path.is_file() and not path.is_symlink():
                used += path.stat().st_size
        except FileNotFoundError:
            continue
    return used, shutil.disk_usage(root).free


def stop(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       capture_output=True, timeout=15, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
    if process.poll() is None:
        process.kill()
    process.wait(timeout=15)


def main(args):
    root = args.directory.resolve()
    root.mkdir(exist_ok=True)
    logs = root / "execution.json"
    if logs.exists() or (root / "execution.log").exists():
        raise ValueError("Use a fresh output directory")
    with (root / "execution.log").open("xb") as log:
        started = time.monotonic()
        initial_bytes, free_bytes = measure(root)
        peak = initial_bytes
        floor = free_bytes
        min_free = 1024**3
        code, reason = 125, "preflight"
        if free_bytes >= min_free and initial_bytes < args.capacity:
            options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {
                "start_new_session": True
            }
            environment = os.environ.copy()
            environment.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg",
                               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
            environment["MPLCONFIGDIR"] = str(root / "mpl-cache")
            try:
                process = subprocess.Popen(args.command, cwd=root, env=environment, stdout=log,
                                           stderr=subprocess.STDOUT, **options)
            except OSError as exc:
                log.write((str(exc) + "\n").encode("utf-8"))
                process = None
                code, reason = 126, "launch_error"
            if process is not None:
                try:
                    reason = "exit"
                    while process.poll() is None:
                        size, free = measure(root)
                        peak, floor = max(peak, size), min(floor, free)
                        if size > args.capacity or free < min_free:
                            reason = "disk_limit"
                            stop(process)
                            break
                        if time.monotonic() - started > args.seconds:
                            reason = "time_limit"
                            stop(process)
                            break
                        time.sleep(0.2)
                    code = process.returncode
                except BaseException:
                    if process.poll() is None:
                        stop(process)
                    raise
        size, free = measure(root)
        if reason == "exit" and (size > args.capacity or free < min_free):
            reason = "disk_limit"
        result = {"argv": args.command, "exit": code, "reason": reason,
                  "wall_seconds": round(time.monotonic() - started, 3),
                  "initial_bytes": initial_bytes, "final_bytes": size,
                  "peak_sampled_bytes": max(peak, size), "minimum_free_sampled": min(floor, free_bytes, free)}
    logs.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if reason == "exit" and code == 0:
        return 0
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("seconds", type=int)
    parser.add_argument("capacity", type=int)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.seconds <= 0 or args.capacity <= 0 or not args.command:
        parser.error("Positive limits and a command are required")
    raise SystemExit(main(args))
