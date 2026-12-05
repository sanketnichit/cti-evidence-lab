"""Verify a study ZIP against its enclosed manifest using the standard library."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"Duplicate JSON key: {key}")
        record[key] = value
    return record


def committed_files(repository, commit):
    """Read the commit's Git blobs without checkout conversions."""
    git = ["git", "--no-replace-objects"]
    environment = {**os.environ, "GIT_NO_LAZY_FETCH": "1"}

    def read_git(*args, input=None):
        try:
            return subprocess.check_output([*git, *args], cwd=repository, env=environment,
                                           input=input, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as error:
            raise ValueError(f"Cannot read commit {commit} from the Git repository") from error

    if read_git("rev-parse", "--verify", f"{commit}^{{commit}}").decode().strip() != commit:
        raise ValueError(f"Expected a commit object for {commit}")
    tree = read_git("ls-tree", "-rz", commit)
    blobs = {}
    for entry in tree.split(b"\0")[:-1]:
        metadata, path = entry.split(b"\t", 1)
        _, kind, object_id = metadata.split()
        if kind == b"blob":
            blobs[path.decode("utf-8")] = object_id
    raw = read_git("cat-file", "--batch", input=b"".join(oid + b"\n" for oid in blobs.values()))
    payload = {}
    with BytesIO(raw) as stream:
        for path, expected in blobs.items():
            object_id, kind, byte_count = stream.readline().split()
            if object_id != expected or kind != b"blob":
                raise ValueError(f"Unexpected committed Git object for {path}")
            payload[path] = stream.read(int(byte_count))
            if stream.read(1) != b"\n":
                raise ValueError(f"Incomplete committed Git object for {path}")
    return payload


def verify_archive(path, *, expected_commit=None, git_repository=None):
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
    result = {"commit": commit, "working_tree_dirty": dirty, "verified_members": len(members)}
    if git_repository is not None:
        if dirty:
            raise ValueError("Git source verification requires a clean study archive")
        source = {name: digest for name, digest in checksums.items() if name.startswith("cti-evidence-lab/")}
        committed = {"cti-evidence-lab/" + name: hashlib.sha256(data).hexdigest()
                     for name, data in committed_files(git_repository, commit).items()}
        if source.keys() != committed.keys():
            raise ValueError("Archive source membership differs from the Git commit. "
                             f"Missing: {sorted(committed.keys() - source.keys())}. "
                             f"Unexpected: {sorted(source.keys() - committed.keys())}.")
        for name, digest in committed.items():
            if source[name] != digest:
                raise ValueError(f"Archive source differs from the Git commit: {name}")
        result["verified_git_source_members"] = len(committed)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expect-commit", help="Require a specific full commit ID in the manifest")
    parser.add_argument("--verify-git", type=Path, metavar="REPOSITORY",
                        help="Compare the archived source with the declared commit in a local Git repository")
    args = parser.parse_args()
    try:
        result = verify_archive(args.archive, expected_commit=args.expect_commit, git_repository=args.verify_git)
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Archive verification failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
