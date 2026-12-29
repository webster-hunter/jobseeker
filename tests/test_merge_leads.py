import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/jobseeker-agent/scripts/merge_leads.py"
SCOUTS = ROOT / "tests/data/scouts"


def run(*names):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(str(SCOUTS / n) for n in names), "--today", "2026-12-29"],
        capture_output=True, text=True)


class MergeTest(unittest.TestCase):
    def setUp(self):
        self.result = run("scout_1.json", "scout_2.json", "scout_3.json")
        self.out = self.result.stdout

    def test_summary_counts(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)
        self.assertIn("Scouts read: 2 of 3. Leads returned: 8. Unique: 5. Duplicates merged: 1. "
                      "Dropped as older than 45 days: 1. Left out as incomplete: 1.", self.out)

    def test_duplicate_is_merged_and_fields_combined(self):
        rows = [line for line in self.out.splitlines() if "Internal Communications Specialist" in line]
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertIn("$62,000 to $70,000", row)                  # pay came from the second scout
        self.assertIn("https://careers.example.org/jobs/123/", row)  # employer link from the first
        self.assertIn("video scripting", row)                     # longer must-have list kept
        self.assertIn("companies: Example Health careers; comms boards: PRSA Jobcenter", row)

    def test_different_job_ids_stay_separate(self):
        # Same company and title, but id=7 is stale and id=8 is current.
        self.assertEqual(self.out.count("| Video Producer |"), 1)
        self.assertIn("j?id=8", self.out)
        self.assertNotIn("j?id=7", self.out)

    def test_same_title_with_two_employer_links_stays_separate(self):
        self.assertEqual(self.out.count("| News Producer | WEXA |"), 2)

    def test_open_without_employer_link_is_downgraded(self):
        row = next(line for line in self.out.splitlines() if "Media Relations Specialist" in line)
        self.assertIn("not confirmed open", row)

    def test_problems_and_unreadable_are_reported(self):
        self.assertIn("scout_3.json: could not be read", self.out)
        self.assertIn("a lead without title, company and url was left out", self.out)
        self.assertIn("date 'last week'", self.out)
        self.assertIn("- LinkedIn: login required. Search: internal communications Columbus", self.out)
        self.assertIn("- PRSA Jobcenter (comms boards)", self.out)

    def test_nothing_usable_fails(self):
        self.assertEqual(run("scout_3.json").returncode, 1)


if __name__ == "__main__":
    unittest.main()
