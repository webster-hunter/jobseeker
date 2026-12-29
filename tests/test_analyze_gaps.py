import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/jobseeker-upskill/scripts/analyze_gaps.py"
DATA = ROOT / "tests" / "data"


def run(*options, applications=DATA / "applications.csv"):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(applications), str(DATA / "requirements.csv"), *options],
        capture_output=True, text=True)


def section(output, name):
    return output.split(f"## {name}\n")[1].split("\n## ")[0]


class AnalyzeTest(unittest.TestCase):
    def test_groups_and_counts(self):
        out = run().stdout
        self.assertIn("Jobs analyzed: 6. Reached interview: 2.", out)
        self.assertIn("| Campaign measurement | 3 of 6 (50%) | 2 | 1 | 2 | 3 | 1 |", section(out, "Consistent"))
        # J008 is only shortlisted, so it must not count.
        self.assertIn("| After Effects | 2 of 6 (33%) | 1 | 1 | 1 | 2 | 1 |", section(out, "Emerging"))
        self.assertIn("SharePoint | 1 of 6", section(out, "One-off"))
        self.assertIn("Live production (2)", section(out, "Always met"))

    def test_reports_bad_and_missing_data(self):
        out = run().stdout
        self.assertIn("Left out, no usable requirement rows: 1 (J009)", out)
        self.assertIn("'J099' is not in the applications file", out)
        self.assertIn("requirements row 14", out)

    def test_include_passed(self):
        self.assertIn("SharePoint | 2 of 7", section(run("--include-passed").stdout, "Emerging"))

    def test_lane_and_small_sample(self):
        out = run("--lane", "comms").stdout
        self.assertIn("Campaign measurement | 3 of 3 (100%)", section(out, "Consistent"))
        self.assertIn("SMALL SAMPLE", out)

    def test_unknown_lane_fails(self):
        self.assertEqual(run("--lane", "nope").returncode, 2)

    def test_missing_column_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "a.csv"
            bad.write_text("Job ID,Title\nJ001,x\n")
            result = run(applications=bad)
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing column(s): status", result.stderr)

    def test_shared_reference_copies_match(self):
        for name in ("tracker-format.md", "storage.md"):
            copies = [ROOT / "skills" / s / "references" / name
                      for s in ("jobseeker-agent", "jobseeker-upskill")]
            self.assertEqual(copies[0].read_text(), copies[1].read_text(), name)


if __name__ == "__main__":
    unittest.main()
