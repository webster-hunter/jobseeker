#!/usr/bin/env python3
"""Zip each skill into dist/<name>.skill, ready to upload to Claude."""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def package(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    name = re.search(r"^name: (.+)$", text, re.M)
    description = re.search(r"^description: (.+)$", text, re.M)
    if not name or name.group(1).strip() != skill.name:
        sys.exit(f"{skill.name}: SKILL.md name must match its folder name")
    if not description or len(description.group(1)) > 1024:
        sys.exit(f"{skill.name}: SKILL.md needs a description of 1,024 characters or fewer")
    target = ROOT / "dist" / f"{skill.name}.skill"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(skill.rglob("*")):
            inner = path.relative_to(skill).parts
            if (path.is_file() and "__pycache__" not in inner and inner[0] != "evals"
                    and path.name != ".DS_Store"):
                archive.write(path, path.relative_to(skill.parent))
    print(f"Built {target}")


if __name__ == "__main__":
    for folder in sorted((ROOT / "skills").iterdir()):
        if (folder / "SKILL.md").is_file():
            package(folder)
