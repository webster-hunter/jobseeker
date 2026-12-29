import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class PackageTest(unittest.TestCase):
    def test_dist_matches_the_skills(self):
        """Fails when a skill changed and package.py was not run before committing."""
        before = {p.name: p.read_bytes() for p in (ROOT / "dist").glob("*")}
        subprocess.run([sys.executable, str(ROOT / "package.py")], check=True, capture_output=True)
        after = {p.name: p.read_bytes() for p in (ROOT / "dist").glob("*")}
        # Compare names only: a diff of two zip files takes minutes to print.
        stale = sorted(n for n in before.keys() | after.keys() if before.get(n) != after.get(n))
        self.assertEqual(stale, [], "dist/ was out of date. It has been rebuilt: commit it.")

    def test_plugin_holds_both_skills_and_no_test_data(self):
        names = zipfile.ZipFile(ROOT / "dist" / "jobseeker.plugin").namelist()
        self.assertIn(".claude-plugin/plugin.json", names)
        self.assertIn("skills/jobseeker-agent/SKILL.md", names)
        self.assertIn("skills/jobseeker-upskill/SKILL.md", names)
        self.assertFalse([n for n in names if "/evals/" in n])


if __name__ == "__main__":
    unittest.main()
