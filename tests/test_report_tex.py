import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.build_report_tex import build


class ReportTexTests(unittest.TestCase):
    def test_archive_is_standalone_and_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.zip"
            second = Path(directory) / "second.zip"
            build(first)
            build(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.namelist(), ["main.tex"])
                source = archive.read("main.tex").decode("utf-8")
                self.assertIn(r"\begin{thebibliography}", source)
                self.assertIn("10.5281/zenodo.24533052", source)
                self.assertIn("Use of generative artificial intelligence (AI)", source)
                self.assertEqual(source.count(r"\begin{picture}"), 2)
                self.assertIn(r"\bigcap_{f \in F(w)} S(f)", source)
                self.assertIn(r"\kappa(w) = \min", source)
                self.assertTrue("README.md#swaps-with-matching-mappings-and-citations" in source,
                                "Missing the alignment evidence index entry")
