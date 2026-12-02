"""Run local queries with the installable occurrence engine."""
import argparse
import json
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from src.record_json import load_object
from src.sequence_investigation import investigate

RELATION_FIELDS = {"relation_id", "source_event", "target_event", "relation"}


def query_record(record, query):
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
    return investigate(mappings, relations, query)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="store_true", help="Show the installed package version")
    commands = parser.add_subparsers(dest="command")
    command = commands.add_parser("query", help="Query a local JSON occurrence graph")
    command.add_argument("--input", type=Path, required=True)
    command.add_argument("--query", nargs=3, required=True, metavar=("FIRST", "MIDDLE", "LAST"))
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
        answer = query_record(load_object(args.input.read_bytes()), args.query)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Query failed: {error}\n")
    print(json.dumps(answer, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
