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
        self.assertIn("| Trained 4 new producers on writing, timing and control room procedure. "
                      "| F003: Trained four new producers |", sheet)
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

    def test_blocks_number_not_in_bank(self):
        self.bullet()["text"] = "Trained 9 new producers."
        self.assert_blocked("9 not in the cited facts")

    def test_blocks_unverified_fact(self):
        self.bullet().update(text="Grew page views 40%.", refs=["F006"])
        self.assert_blocked("F006 is unverified")

    def test_blocks_unknown_fact(self):
        self.bullet()["refs"] = ["F099"]
        self.assert_blocked("F099 is not in the bank")

    def test_blocks_missing_refs(self):
        del self.bullet()["refs"]
        self.assert_blocked("no refs")


if __name__ == "__main__":
    unittest.main()
