#!/usr/bin/env python3
"""Zip the skill into dist/media-career-agent.skill, ready to upload to Claude."""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "media-career-agent"


def main():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    name = re.search(r"^name: (.+)$", text, re.M)
    description = re.search(r"^description: (.+)$", text, re.M)
    if not name or name.group(1).strip() != SKILL.name:
        sys.exit("SKILL.md name must match its folder name")
    if not description or len(description.group(1)) > 1024:
        sys.exit("SKILL.md needs a description of 1,024 characters or fewer")
    target = ROOT / "dist" / f"{SKILL.name}.skill"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SKILL.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
                archive.write(path, path.relative_to(SKILL.parent))
    print(f"Built {target}")


if __name__ == "__main__":
    main()
