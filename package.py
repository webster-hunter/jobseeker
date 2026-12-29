#!/usr/bin/env python3
"""Build the files people install: dist/jobseeker.plugin (both skills in one file)
and one dist/<name>.skill per skill as a fallback. Output is the same on every run."""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP = {"__pycache__", ".DS_Store"}


def skill_files(skill):
    """Yield every file a skill ships. Behavior tests in evals/ stay out."""
    for path in sorted(skill.rglob("*")):
        inner = path.relative_to(skill).parts
        if path.is_file() and inner[0] != "evals" and not SKIP & set(inner):
            yield path


def check(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    name = re.search(r"^name: (.+)$", text, re.M)
    description = re.search(r"^description: (.+)$", text, re.M)
    if not name or name.group(1).strip() != skill.name:
        sys.exit(f"{skill.name}: SKILL.md name must match its folder name")
    if not description or len(description.group(1)) > 1024:
        sys.exit(f"{skill.name}: SKILL.md needs a description of 1,024 characters or fewer")


def write_zip(target, entries):
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, name in entries:
            # A fixed date keeps the file identical when nothing changed.
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    print(f"Built {target.relative_to(ROOT)}")


def main():
    skills = [f for f in sorted((ROOT / "skills").iterdir()) if (f / "SKILL.md").is_file()]
    for skill in skills:
        check(skill)
        write_zip(ROOT / "dist" / f"{skill.name}.skill",
                  [(p, p.relative_to(skill.parent).as_posix()) for p in skill_files(skill)])
    manifest = ROOT / ".claude-plugin" / "plugin.json"
    name = json.loads(manifest.read_text(encoding="utf-8"))["name"]
    entries = [(manifest, ".claude-plugin/plugin.json"), (ROOT / "README.md", "README.md"),
               (ROOT / "LICENSE", "LICENSE")]
    entries += [(p, p.relative_to(ROOT).as_posix()) for skill in skills for p in skill_files(skill)]
    write_zip(ROOT / "dist" / f"{name}.plugin", entries)


if __name__ == "__main__":
    main()
