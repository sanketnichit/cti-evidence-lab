import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import zipfile

from decode_export import decode
from verify_attempts import audit


ROOT = Path(__file__).resolve().parent


class PublicReplayChecks(TestCase):
    def test_decoder_reads_only_the_dot_artifact(self):
        with zipfile.ZipFile(ROOT / "CONSTRUCTED_EXPORTS.zip") as bundle, TemporaryDirectory() as work:
            member = next(n for n in bundle.namelist()
                          if n.startswith("collision/") and "192.0.2.1" in n and n.endswith(".dot"))
            path = Path(work) / "original.dot"
            path.write_bytes(bundle.read(member))
            (path.parent / "attempts.json").write_text("deliberately invalid", encoding="utf-8")
            original_open = Path.open

            def only_dot(location, *args, **kwargs):
                self.assertEqual(location, path)
                return original_open(location, *args, **kwargs)

            with mock.patch.object(Path, "open", only_dot):
                result = decode(path)
            self.assertEqual((result["victim"], len(result["attempts"])), ("192.0.2.1", 3))
            self.assertTrue(all(attempt[0]["attacker"] for attempt in result["attempts"]))

    def test_published_fixture_manifest_replays(self):
        manifest = json.loads((ROOT / "PUBLIC_EVIDENCE_MANIFEST.json").read_text(encoding="utf-8"))
        archive = ROOT / "CONSTRUCTED_EXPORTS.zip"
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), manifest["archive_sha256"])
        with zipfile.ZipFile(archive) as bundle, TemporaryDirectory() as work:
            self.assertEqual(set(bundle.namelist()), set(manifest["members"]))
            for name, digest in manifest["members"].items():
                self.assertEqual(hashlib.sha256(bundle.read(name)).hexdigest(), digest)
            bundle.extractall(work)
            result = audit(Path(work))
        self.assertEqual(len(result["graphs"]), 8)
        self.assertFalse(result["incomplete"])
        self.assertEqual(len(result["scopes_without_export"]), 1)
        self.assertTrue(all(g["decoded_attempt_metadata_matches"] for g in result["graphs"]))
        for mode, expected in (("contiguous", (28, 6)), ("subsequence", (52, 9))):
            diagnostic = [g["metrics"][mode]["scores"]["unconstrained_graph"] for g in result["graphs"]]
            self.assertEqual((sum(x["queries"] for x in diagnostic),
                              sum(x["false_support"] for x in diagnostic)), expected)
