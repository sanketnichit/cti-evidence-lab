import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.reproduce_study import source_snapshot
from scripts.verify_study_archive import verify_archive


class StudyArchiveTests(unittest.TestCase):
    def test_clean_snapshot_uses_commit_bytes_and_dirty_snapshot_uses_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", "-c", "core.autocrlf=false", *args], cwd=root)

            git("init", "--quiet")
            source = root / "result.txt"
            source.write_bytes(b"result\n")
            git("add", "result.txt")
            git("-c", "user.name=Archive Test", "-c", "user.email=archive@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Record result")
            commit = git("rev-parse", "HEAD").decode().strip()
            source.write_bytes(b"result\r\n")
            (root / "draft.txt").write_bytes(b"draft\n")

            self.assertEqual(source_snapshot(root, commit, dirty=False), {"result.txt": b"result\n"})
            self.assertEqual(source_snapshot(root, commit, dirty=True),
                             {"result.txt": b"result\r\n", "draft.txt": b"draft\n"})

    def test_rewritten_member_with_valid_crc_fails_manifest_verification(self):
        data = b"recorded result"
        member = "generated/results.json"
        manifest = {
            "repository_commit": "a" * 40,
            "working_tree_dirty": False,
            "files_sha256": {member: hashlib.sha256(data).hexdigest()},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "study.zip"
            for payload in (data, b"changed result"):
                with ZipFile(path, "w") as archive:
                    archive.writestr(member, payload)
                    archive.writestr("manifest.json", json.dumps(manifest))
                if payload == data:
                    self.assertEqual(verify_archive(path)["verified_members"], 1)
                else:
                    with ZipFile(path) as archive:
                        self.assertIsNone(archive.testzip())
                    with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                        verify_archive(path)
