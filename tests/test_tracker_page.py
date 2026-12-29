import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "skills/jobseeker-agent/assets/jobseeker-tracker.html"
JOBS = ROOT / "tests/data/tracker_jobs.json"
SCRIPT = ROOT / "skills/jobseeker-upskill/scripts/analyze_gaps.py"


def from_script(*options):
    """Read the script's tables back into {group: {skill: numbers}}."""
    out = subprocess.run([sys.executable, str(SCRIPT), str(JOBS), *options],
                         capture_output=True, text=True, check=True).stdout
    groups = {}
    for name in ("Consistent", "Emerging", "One-off"):
        rows = re.findall(r"^\| (?!Skill|---)(.+?) \| (\d+) of \d+ \(\d+%\) \| (\d+) \| \d+ \| (\d+) \| (\d+) \| (\d+) \|$",
                          out.split(f"## {name}\n")[1].split("\n## ")[0], re.M)
        groups[name] = [(r[0], *map(int, r[1:])) for r in rows]
    total, interviews = map(int, re.search(r"Jobs analyzed.*?: (\d+)\. Reached interview: (\d+)", out).groups())
    return total, interviews, groups


def from_page(**options):
    out = subprocess.run(["node", str(ROOT / "tests/page/gaps.js"), str(PAGE), str(JOBS), json.dumps(options)],
                         capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    groups = {name: [(r["skill"], r["short"], r["gap"], r["required"], r["asked"], r["interviews"])
                     for r in data["groups"][key]]
              for name, key in (("Consistent", "consistent"), ("Emerging", "emerging"), ("One-off", "oneoff"))}
    return data["total"], data["interviews"], groups


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class PageMatchesScriptTest(unittest.TestCase):
    def test_same_counts(self):
        for script, page in (((), {}), (("--include-passed",), {"includePassed": True}), (("--lane", "Comms"), {"lane": "Comms"})):
            with self.subTest(options=script):
                self.assertEqual(from_script(*script), from_page(**page))

    def test_expected_result(self):
        total, interviews, groups = from_page()
        self.assertEqual((total, interviews), (6, 2))
        self.assertEqual(groups["Consistent"], [("Campaign measurement", 3, 2, 2, 3, 1)])


class PageFileTest(unittest.TestCase):
    def test_has_no_personal_or_sample_data(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('name="jobseeker-tracker-version"', text)
        self.assertNotIn("innerHTML", text)
        self.assertNotIn("Rivera", text)


if __name__ == "__main__":
    unittest.main()
