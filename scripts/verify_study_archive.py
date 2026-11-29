"""Verify a study ZIP against its enclosed manifest using the standard library."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"Duplicate JSON key: {key}")
        record[key] = value
    return record


def verify_archive(path, *, expected_commit=None):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("The ZIP contains duplicate member names")
        for name in names:
            if "\\" in name or ":" in name or set(name.split("/")) & {"", ".", ".."}:
                raise ValueError(f"Unexpected ZIP member path: {name!r}")
        if "manifest.json" not in names:
            raise ValueError("The ZIP has no manifest.json")
        manifest = json.loads(archive.read("manifest.json"), object_pairs_hook=unique_keys)
        if not isinstance(manifest, dict):
            raise ValueError("Expected a JSON manifest object")
        commit = manifest.get("repository_commit")
        dirty = manifest.get("working_tree_dirty")
        checksums = manifest.get("files_sha256")
        if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ValueError("Invalid manifest commit")
        if type(dirty) is not bool or not isinstance(checksums, dict) or not checksums:
            raise ValueError("Invalid manifest checkout state or checksum listing")
        if expected_commit is not None and commit != expected_commit:
            raise ValueError(f"Manifest commit {commit} differs from the expected commit")
        members = set(names) - {"manifest.json"}
        if members != set(checksums):
            raise ValueError(f"ZIP membership differs from the manifest. "
                             f"Missing: {sorted(set(checksums) - members)}. "
                             f"Unlisted: {sorted(members - set(checksums))}.")
        for name, expected in checksums.items():
            if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
                raise ValueError(f"Invalid SHA-256 for {name}")
            with archive.open(name) as file:
                actual = hashlib.file_digest(file, "sha256").hexdigest()
            if actual != expected:
                raise ValueError(f"SHA-256 mismatch for {name}")
    return {"commit": commit, "working_tree_dirty": dirty, "verified_members": len(members)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expect-commit", help="Require a specific full commit ID in the manifest")
    args = parser.parse_args()
    try:
        result = verify_archive(args.archive, expected_commit=args.expect_commit)
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Archive verification failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
