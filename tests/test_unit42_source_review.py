import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.build_reviewer_packets import csv_text
from scripts.unit42_source_review import FORMS, build, packet, validate


class Unit42SourceReviewTests(unittest.TestCase):
    def test_packet_contains_only_sources_instructions_and_blank_forms(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with ZipFile(build(root, "R01")) as archive:
                self.assertEqual(set(archive.namelist()), {*FORMS, "packet.json", "sources.csv", "REVIEW_GUIDE.md"})
                for name in ("actions.csv", "relations.csv"):
                    self.assertEqual(len(archive.read(name).splitlines()), 1)
                archive.extractall(root)
            with self.assertRaisesRegex(ValueError, "completion"):
                validate(root)

    def test_chain_requires_two_explicit_hops_in_same_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with ZipFile(build(root, "R01")) as archive:
                archive.extractall(root)
            posts = packet("R01")[0]["post_ids"]
            reviews = [
                {"post_id": post, "completion": "COMPLETE", "prior_exposure": "NONE",
                 "coverage": "CHAIN_ESTABLISHED" if post == posts[0] else "NO_EXPLICIT_CHAIN",
                 "scope_locator": "Synthetic example, paragraph 1", "notes": "Test fixture"}
                for post in posts
            ]
            actions = [{"post_id": posts[0], "episode_id": "E1", "action_id": action,
                        "description": f"Action {action}", "outcome": "REPORTED",
                        "locator": "Synthetic example, paragraph 1", "rationale": "Test fixture"}
                       for action in "abc"]
            relations = [
                {"post_id": posts[0], "episode_id": "E1", "from_action": first, "to_action": second,
                 "decision": "BEFORE", "locator": "Synthetic example, paragraph 1", "rationale": "Test fixture"}
                for first, second in (("a", "b"), ("b", "c"))
            ]
            for name, data in (("reviews.csv", reviews), ("actions.csv", actions), ("relations.csv", relations)):
                (root / name).write_text(csv_text(FORMS[name], data), encoding="utf-8")
            self.assertEqual(validate(root)["posts"][0]["submitted_paths"], 1)
            relations[1]["decision"] = "UNCERTAIN"
            (root / "relations.csv").write_text(csv_text(FORMS["relations.csv"], relations), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "retained ordering disagree"):
                validate(root)
