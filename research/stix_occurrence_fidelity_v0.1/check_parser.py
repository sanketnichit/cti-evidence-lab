"""Compare strict and custom-object parsing with the isolated stix2 library."""
import argparse
from collections import Counter
from importlib.metadata import version
import json
from pathlib import Path

from stix2 import parse
from stix2.exceptions import STIXError

from compare import VIEWS, dump


def parse_result(text, allow_custom):
    try:
        obj = parse(text, version="2.1", allow_custom=allow_custom)
    except (STIXError, ValueError, TypeError) as error:
        return {"accepted": False, "error": type(error).__name__, "message": str(error)}
    members = obj.get("objects", []) if hasattr(obj, "get") else []
    encoded = obj if isinstance(obj, dict) else json.loads(obj.serialize())
    # Exact JSON value equality deliberately counts normalization and added defaults.
    return {"accepted": True, "exact_json": encoded == json.loads(text),
            "type": type(obj).__name__, "raw_members": dict(Counter(
                item["type"] for item in members if isinstance(item, dict)))}


def run(comparison_directory, schema_directory):
    paths = [p for p in sorted(comparison_directory.glob("*.json"))
             if any(p.stem.endswith("-" + view) for view in VIEWS)]
    if len(paths) != 42:
        raise ValueError("Expected all 42 frozen comparison bundles")
    paths += [schema_directory / name for name in ("example_2.1.json", "example_2.2.json")]
    checks = {}
    for path in paths:
        text = path.read_text(encoding="utf-8")
        checks[path.name] = {mode: parse_result(text, allow_custom)
                             for mode, allow_custom in (("strict", False), ("allow_custom", True))}
    return {"parser": "stix2", "version": version("stix2"), "checks": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("schemas", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = dump(run(args.comparison, args.schemas))
    with args.output.open("xb") as handle:
        handle.write(data)
