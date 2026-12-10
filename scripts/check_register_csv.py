"""Preflight one candidate CSV against an archived blank register header."""
import argparse
import csv
from pathlib import Path

from src.annotation_validation import read_exact_register


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path, help="Archived CSV with the expected header")
    parser.add_argument("candidate", type=Path, help="CSV to check without changing it")
    args = parser.parse_args()
    try:
        with args.template.open(encoding="utf-8-sig", newline="") as handle:
            fields = next(csv.reader(handle, strict=True), [])
        if not fields or not all(fields) or len(set(fields)) != len(fields):
            raise ValueError("Template must have a nonempty header with unique columns")
        rows = read_exact_register(args.candidate, fields)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Register preflight failed: {error}\n")
    print(f"Register structure verified: {len(rows)} data records")


if __name__ == "__main__":
    main()
