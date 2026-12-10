"""Run local queries with the installable occurrence engine."""
import argparse
import json
import re
from importlib.metadata import PackageNotFoundError, version
from itertools import chain
from pathlib import Path

from src.record_json import load_object_file
from src.sequence_investigation import investigate

RELATION_FIELDS = {"relation_id", "source_event", "target_event", "relation"}
ATTACK_ID = re.compile(r"T[0-9]{4}(?:\.[0-9]{3})?")


def query_record(record, query, *, summary_only=False, diagnostic_limit=25, attack=False):
    if set(record) != {"mappings", "relations"}:
        raise ValueError("Expected mappings and relations fields")
    mappings, relations = record["mappings"], record["relations"]
    if not isinstance(mappings, dict) or any(not isinstance(labels, list) for labels in mappings.values()):
        raise ValueError("Mappings must be an object with label arrays")
    if not isinstance(relations, list) or any(
        not isinstance(row, dict) or set(row) != RELATION_FIELDS
        or any(not isinstance(value, str) or not value.strip() for value in row.values())
        for row in relations
    ):
        raise ValueError("Each relation requires an ID, source event, target event and relation type")
    if attack and any(not isinstance(label, str) or ATTACK_ID.fullmatch(label) is None
                      for label in chain(query, chain.from_iterable(mappings.values()))):
        raise ValueError("ATT&CK labels must be exact technique IDs such as T1021 or T1021.001")
    return investigate(mappings, relations, query, summary_only=summary_only,
                       diagnostic_limit=diagnostic_limit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="store_true", help="Show the installed package version")
    commands = parser.add_subparsers(dest="command")
    command = commands.add_parser("query", help="Query a local JSON occurrence graph")
    command.add_argument("--input", type=Path, required=True)
    command.add_argument("--query", nargs=3, required=True, metavar=("FIRST", "MIDDLE", "LAST"))
    mode = command.add_mutually_exclusive_group()
    mode.add_argument("--summary-only", action="store_true", help="Return exact counts without records")
    mode.add_argument("--details", action="store_true", help="Raise the default sample from 25 to 250 per group")
    command.add_argument("--diagnostic-limit", type=int, help="Maximum records per group, from 0 to 5000")
    command.add_argument("--attack", action="store_true", help="Require exact ATT&CK technique ID syntax")
    args = parser.parse_args()
    if args.version:
        try:
            print(version("cti-evidence-lab"))
        except PackageNotFoundError:
            parser.error("Install CTI Evidence Lab to read the package version")
        return
    if args.command is None:
        parser.error("Choose query or --version")
    try:
        limit = args.diagnostic_limit if args.diagnostic_limit is not None else (250 if args.details else 25)
        if not 0 <= limit <= 5000:
            raise ValueError("Diagnostic limit must be between 0 and 5000")
        if args.summary_only and args.diagnostic_limit is not None:
            raise ValueError("A diagnostic limit requires record output")
        answer = query_record(load_object_file(args.input), args.query,
                              summary_only=args.summary_only, diagnostic_limit=limit, attack=args.attack)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Query failed: {error}\n")
    print(json.dumps(answer, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
