"""Generate isolated textual fixture inputs and run the pinned EXTRACTOR matrix."""

import argparse
import hashlib
import html
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys

REVISION = "f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(checkout, appendix_html, output):
    upstream = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=checkout)
    if upstream.decode().strip() != REVISION:
        raise ValueError("EXTRACTOR checkout differs from the frozen revision")
    source = appendix_html.read_text(encoding="utf-8")
    appendix = source.split('<section id="A1.SS2"', 1)[1].split("</section>", 1)[0]
    paragraphs = re.findall(
        r'<p id="A1\.SS2\.p\d+\.\d+" class="ltx_p">(.*?)</p>', appendix, re.S
    )
    if not paragraphs:
        raise ValueError("CRUcialG v1 Appendix B paragraphs not found")
    text = [" ".join(html.unescape(re.sub(r"<[^>]*>", "", p)).split()) for p in paragraphs]
    sample = output / "extractor-original-input.txt"
    sample.write_bytes(subprocess.check_output(["git", "show", "HEAD:input.txt"], cwd=checkout))
    rendered = output / "asyncrat-appendix-b.txt"
    rendered.write_bytes(("\n\n".join(text) + "\n").encode("utf-8"))
    return sample, rendered


def run(args):
    checkout = args.checkout.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    inputs = prepare(checkout, args.appendix_html, output)
    version = subprocess.check_output([args.python, "-VV"], text=True).strip()
    if not version.startswith("Python 3.7."):
        raise ValueError("Use an isolated Python 3.7 interpreter")
    results = []
    for source, asterisk, rmdup in itertools.product(inputs, ("true", "false"), ("true", "false")):
        name = f"{source.stem}-a{asterisk}-d{rmdup}"
        dot = output / f"{name}.dot"
        if dot.exists():
            raise ValueError(f"Use a fresh output directory. Existing DOT at {dot}")
        cmd = [args.python, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--headless", str(checkout)]
        cmd += [
            "--asterisk", asterisk, "--rmdup", rmdup, "--crf", "true", "--elip", "true",
            "--input_file", str(source), "--gname", str(dot.with_suffix("")),
        ]
        log = output / f"{name}.log"
        try:
            with log.open("wb") as stream:
                result = subprocess.run(cmd, cwd=checkout, stdout=stream,
                                        stderr=subprocess.STDOUT, timeout=args.timeout)
            code = result.returncode
        except subprocess.TimeoutExpired:
            code = None
        results.append({
            "command": cmd, "exit_code": code, "timed_out": code is None,
            "input_sha256": sha256(source), "log": log.name,
            "dot": dot.name if dot.is_file() else None,
            "dot_sha256": sha256(dot) if dot.is_file() else None,
        })
    record = {"environment": version, "revision": REVISION,
              "appendix_html_sha256": sha256(args.appendix_html), "runs": results}
    (output / "matrix.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return 0 if all(r["exit_code"] == 0 and r["dot"] for r in results) else 1


def headless(checkout, flags):
    """Keep upstream DOT emission and bypass the desktop viewer."""
    import runpy
    from graphviz import Digraph

    Digraph.view = Digraph.save
    sys.path.insert(0, checkout)
    entry = str(Path(checkout) / "main.py")
    sys.argv = [entry] + flags
    runpy.run_path(entry, run_name="__main__")


def main():
    if sys.argv[1:2] == ["--headless"]:
        headless(sys.argv[2], sys.argv[3:])
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "appendix-html", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--python", required=True, help="Absolute path of isolated Python 3.7")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds per cell")
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
