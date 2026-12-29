#!/usr/bin/env python3
"""Count which skills keep coming up short across job applications.

Usage: python analyze_gaps.py jobs.json [--lane NAME] [--include-passed]
       python analyze_gaps.py applications.csv requirements.csv [--lane NAME] [--include-passed]

jobs.json is the tracker page's "jobs" collection: a JSON array, or one JSON object per line.
The counting rules here must match computeGaps in the tracker page. A test compares them.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

APPLIED = {"applied", "interview", "offer", "rejected", "no response", "withdrawn"}
KNOWN = APPLIED | {"shortlisted", "drafting", "passed"}
RATINGS = {"strong": 0, "partial": 1, "gap": 2}
TYPES = {"required", "preferred"}
MIN_JOBS, MIN_SHARE, SMALL_SAMPLE = 3, 0.30, 5


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(2)


def read(path, columns):
    if not path.is_file():
        fail(f"File not found: {path}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
                for row in csv.DictReader(handle)]
    missing = [c for c in columns if rows and c not in rows[0]]
    if missing:
        fail(f"{path.name} is missing column(s): {', '.join(missing)}")
    return [row for row in rows if any(row.values())]


def read_json(path):
    """Turn the tracker page's jobs into the same rows the CSV files give."""
    if not path.is_file():
        fail(f"File not found: {path}")
    text = path.read_text(encoding="utf-8-sig").strip()
    try:
        found = json.loads(text) if text.startswith("[") else [json.loads(x) for x in text.splitlines() if x.strip()]
    except ValueError as error:
        fail(f"{path.name} is not valid JSON: {error}")
    applications, requirements = [], []
    for item in found:
        job = item.get("data") if isinstance(item, dict) and isinstance(item.get("data"), dict) else item
        if not isinstance(job, dict):
            fail(f"{path.name}: every entry must be a job")
        job_id = str(item.get("id") or job.get("id") or "")
        if not job_id:
            fail(f"{path.name}: a job has no id")
        notes = str(job.get("notes") or "") + (" reached interview" if job.get("reached_interview") is True else "")
        applications.append({"job id": job_id, "status": str(job.get("status") or ""),
                             "lane": str(job.get("lane") or ""), "notes": notes})
        for req in job.get("requirements") or []:
            if isinstance(req, dict):
                requirements.append({"job id": job_id, **{k: str(req.get(k) or "").strip() for k in ("skill", "type", "rating")}})
    return applications, requirements


def select_jobs(rows, lane, include_passed):
    jobs, warnings = {}, []
    wanted = APPLIED | ({"passed"} if include_passed else set())
    seen = set()
    for row in rows:
        job, status = row["job id"], row["status"].lower()
        if job in seen:
            fail(f"Job ID {job} appears twice in the applications file")
        seen.add(job)
        if status not in KNOWN:
            warnings.append(f"{job}: unknown status '{row['status']}', left out")
        elif status in wanted and (not lane or row.get("lane", "").lower() == lane.lower()):
            interviewed = status in ("interview", "offer") or "reached interview" in row.get("notes", "").lower()
            jobs[job] = interviewed
    return jobs, seen, warnings


def tally(rows, jobs, known_jobs, warnings):
    """Return per-skill, per-job worst rating, so repeats within one posting count once."""
    skills, names, covered = defaultdict(dict), {}, set()
    for number, row in enumerate(rows, 2):
        job, skill = row["job id"], " ".join(row["skill"].split())
        rating, kind = row["rating"].lower(), row["type"].lower()
        if job not in known_jobs:
            warnings.append(f"requirements row {number}: Job ID '{job}' is not in the applications file")
            continue
        if job not in jobs:
            continue
        if not skill or rating not in RATINGS or kind not in TYPES:
            warnings.append(f"requirements row {number}: needs a skill, a valid rating and a valid type, left out")
            continue
        covered.add(job)
        key = skill.lower()
        names.setdefault(key, skill)
        old_rating, old_required = skills[key].get(job, ("strong", False))
        worst = max(old_rating, rating, key=RATINGS.get)
        skills[key][job] = (worst, old_required or kind == "required")
    return skills, names, covered


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("applications", type=Path)
    parser.add_argument("requirements", type=Path, nargs="?")
    parser.add_argument("--lane")
    parser.add_argument("--include-passed", action="store_true")
    args = parser.parse_args()

    if args.requirements:
        applications = read(args.applications, ["job id", "status"])
        requirements = read(args.requirements, ["job id", "skill", "type", "rating"])
    else:
        applications, requirements = read_json(args.applications)
    jobs, known_jobs, warnings = select_jobs(applications, args.lane, args.include_passed)
    skills, names, covered = tally(requirements, jobs, known_jobs, warnings)
    total = len(covered)
    if not total:
        fail("No matching jobs with requirement rows. Check statuses, lane name and Job IDs.")

    groups = {"Consistent": [], "Emerging": [], "One-off": []}
    met = []
    for key, by_job in skills.items():
        short = {j: v for j, v in by_job.items() if v[0] != "strong"}
        if not short:
            met.append((len(by_job), names[key]))
            continue
        count = len(short)
        group = ("Consistent" if count >= MIN_JOBS and count / total >= MIN_SHARE
                 else "Emerging" if count >= 2 else "One-off")
        groups[group].append({
            "skill": names[key], "short": count, "asked": len(by_job),
            "gap": sum(v[0] == "gap" for v in short.values()),
            "required": sum(v[1] for v in short.values()),
            "interviews": sum(jobs[j] for j in short),
        })

    scope = f" in lane '{args.lane}'" if args.lane else ""
    print(f"Jobs analyzed{scope}: {total}. Reached interview: {sum(jobs[j] for j in covered)}.")
    uncovered = sorted(set(jobs) - covered)
    if uncovered:
        print(f"Left out, no usable requirement rows: {len(uncovered)} ({', '.join(uncovered)})")
    if total < SMALL_SAMPLE:
        print(f"SMALL SAMPLE: under {SMALL_SAMPLE} jobs. Treat everything as an early signal.")
    for group, rows in groups.items():
        rows.sort(key=lambda r: (-r["required"], -r["short"], -r["gap"], r["skill"].lower()))
        print(f"\n## {group}")
        if not rows:
            print("None")
            continue
        print("| Skill | Short in | Full gap | Partial | Required (of short) | Asked for in | Short but reached interview |")
        print("|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['skill']} | {r['short']} of {total} ({r['short'] / total:.0%}) | {r['gap']} | "
                  f"{r['short'] - r['gap']} | {r['required']} | {r['asked']} | {r['interviews']} |")
    if met:
        met.sort(key=lambda m: (-m[0], m[1].lower()))
        print("\n## Always met")
        print(", ".join(f"{name} ({count})" for count, name in met[:10]))
    if warnings:
        print("\n## Data problems")
        print("\n".join(f"- {w}" for w in warnings))


if __name__ == "__main__":
    main()
