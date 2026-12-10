"""Parse and compare JSON records at the export verification boundary."""
import json
import math
from pathlib import Path

MAX_JSON_BYTES = 8 * 1024 * 1024
MAX_JSON_DEPTH = 64


def _unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"Duplicate JSON key: {key}")
        record[key] = value
    return record


def _invalid_constant(value):
    raise ValueError(f"Non-finite JSON number: {value}")


def _finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        _invalid_constant(value)
    return number


def load_object(raw):
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"JSON input exceeds {MAX_JSON_BYTES} bytes")
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    depth = 0
    quoted = escaped = False
    for char in raw:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError(f"JSON nesting exceeds {MAX_JSON_DEPTH} levels")
        elif char in "]}":
            depth -= 1
    try:
        value = json.loads(raw, object_pairs_hook=_unique_keys,
                           parse_constant=_invalid_constant, parse_float=_finite_float)
    except RecursionError as error:
        raise ValueError("JSON nesting is excessive") from error
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def load_object_file(path):
    with Path(path).open("rb") as handle:
        return load_object(handle.read(MAX_JSON_BYTES + 1))


def same_record(value, expected):
    options = {"sort_keys": True, "separators": (",", ":"), "allow_nan": False}
    return json.dumps(value, **options) == json.dumps(expected, **options)
