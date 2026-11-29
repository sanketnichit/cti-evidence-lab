import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.verify_study_archive import verify_archive


class StudyArchiveTests(unittest.TestCase):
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
