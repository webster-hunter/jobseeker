import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "jobseeker-agent"
BANK = ROOT / "tests" / "sample_bank.md"


class BuildTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.resume = json.loads((SKILL / "assets/example_resume.json").read_text())

    def build(self, doc):
        source = self.dir / "content.json"
        source.write_text(json.dumps(doc))
        return subprocess.run(
            [sys.executable, str(SKILL / "scripts/build_application.py"), str(source),
             "--bank", str(BANK), "--out", str(self.dir / "out")],
            capture_output=True, text=True)

    def bullet(self):
        return self.resume["sections"][0]["entries"][0]["bullets"][1]

    def assert_blocked(self, message):
        result = self.build(self.resume)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stdout)
        self.assertFalse((self.dir / "out").exists())

    def test_examples_build(self):
        for name in ("example_resume", "example_letter"):
            doc = json.loads((SKILL / f"assets/{name}.json").read_text())
            result = self.build(doc)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for suffix in (".docx", ".txt"):
                self.assertTrue((self.dir / "out" / (doc["file_name"] + suffix)).exists())

    def test_claim_sheet_pairs_lines_with_facts(self):
        self.assertEqual(self.build(self.resume).returncode, 0)
        sheet = (self.dir / "out" / (self.resume["file_name"] + "_claim_check.md")).read_text()
        self.assertIn("| Trained 4 new coordinators on scheduling, records and front desk procedure. "
                      "| F003: Trained four new coordinators |", sheet)
        self.assertNotIn("interview)", sheet)  # source notes stay out

    def test_claim_sheet_flags_lines_without_facts(self):
        letter = json.loads((SKILL / "assets/example_letter.json").read_text())
        self.assertEqual(self.build(letter).returncode, 0)
        sheet = (self.dir / "out" / (letter["file_name"] + "_claim_check.md")).read_text()
        self.assertIn("NO FACTS", sheet)

    def test_reads_a_bank_exported_from_a_document(self):
        # Markdown exports can escape brackets and change the bullet character.
        exported = self.dir / "exported.md"
        exported.write_text(BANK.read_text().replace("- [F", "* \\[F").replace("] ", "\\] ", 6)
                            .replace("(confirmed", "\\(confirmed"))
        self.assertIn("\\[F001\\]", exported.read_text())
        source = self.dir / "content.json"
        source.write_text(json.dumps(self.resume))
        result = subprocess.run(
            [sys.executable, str(SKILL / "scripts/build_application.py"), str(source),
             "--bank", str(exported), "--out", str(self.dir / "out")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def page_bank(self, level="strong"):
        """The same career record as the tracker page stores it."""
        data = {
            "experience": [{"id": "E001", "data": {"title": "Operations Coordinator", "org": "Example Clinic (fictional)", "start": "June 2021", "status": "confirmed"}},
                           {"id": "E002", "title": "B.A. Business", "org": "Example State University", "end": "2021", "status": "confirmed"},
                           {"id": "E003", "removed": True}],
            "facts": [{"id": "F002", "entry": "E001", "text": "Runs the weekday staff briefing, 30 minutes", "status": "confirmed"},
                      {"id": "F003", "entry": "E001", "text": "Trained four new coordinators", "status": "confirmed"}],
            "skills": [{"id": "S001", "name": "Epic", "level": level, "status": "confirmed"}],
        }
        paths = []
        for i, (name, rows) in enumerate(data.items()):
            path = self.dir / f"{name}.json"
            path.write_text(json.dumps(rows) if i else "\n".join(json.dumps(r) for r in rows))
            paths.append(str(path))
        experience, skills, education = self.resume["sections"]
        self.resume["summary"]["refs"] = ["E001", "F002"]
        experience["entries"][0]["refs"] = ["E001"]
        skills["items"][0]["refs"] = ["S001"]
        education["entries"][0]["refs"] = ["E002"]
        return paths

    def build_from_page(self, paths):
        source = self.dir / "content.json"
        source.write_text(json.dumps(self.resume))
        return subprocess.run([sys.executable, str(SKILL / "scripts/build_application.py"), str(source),
                               "--bank", *paths, "--out", str(self.dir / "out")], capture_output=True, text=True)

    def test_builds_from_the_tracker_page(self):
        result = self.build_from_page(self.page_bank())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_skill_being_learned_must_be_labeled(self):
        paths = self.page_bank(level="learning")
        self.assertIn("S001 is learning, not confirmed", self.build_from_page(paths).stdout)
        self.resume["sections"][1]["items"][0]["text"] = "Epic (learning)"
        self.assertEqual(self.build_from_page(paths).returncode, 0)

    def test_job_title_must_match_the_record(self):
        paths = self.page_bank()
        entry = self.resume["sections"][0]["entries"][0]
        entry["title"] = "Senior Operations Coordinator"
        self.assertIn("does not match the record", self.build_from_page(paths).stdout)
        entry["title"] = "Operations Coordinator (daily clinic service)"
        self.assertEqual(self.build_from_page(paths).returncode, 0)

    def test_removed_item_cannot_be_cited(self):
        paths = self.page_bank()
        self.bullet()["refs"] = ["E003"]
        self.assertIn("E003 is not in the bank", self.build_from_page(paths).stdout)

    def test_blocks_number_not_in_bank(self):
        self.bullet()["text"] = "Trained 9 new coordinators."
        self.assert_blocked("9 not in the cited facts")

    def test_blocks_unverified_fact(self):
        self.bullet().update(text="Cut order errors 40%.", refs=["F006"])
        self.assert_blocked("F006 is unverified")

    def test_blocks_unknown_fact(self):
        self.bullet()["refs"] = ["F099"]
        self.assert_blocked("F099 is not in the bank")

    def test_blocks_missing_refs(self):
        del self.bullet()["refs"]
        self.assert_blocked("no refs")


if __name__ == "__main__":
    unittest.main()
