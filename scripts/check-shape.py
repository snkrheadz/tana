"""Fail if tana grows back: three skills, small files, links that resolve.

Usage: python3 -I scripts/check-shape.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = {"principles", "goals", "research"}
SKILL_BYTES, DESCRIPTION_CHARS, PROJECT_BYTES = 5000, 320, 2500

errors = []
base = ROOT / "plugins/tana/skills"
found = {p.name for p in base.iterdir() if p.is_dir()}
if found != SKILLS:
    errors.append(f"skills are {sorted(found)}, expected {sorted(SKILLS)}")
for path in sorted(base.glob("*/SKILL.md")):
    text = path.read_text(encoding="utf-8")
    name = path.parent.name
    if len(text.encode()) > SKILL_BYTES:
        errors.append(f"{name}: SKILL.md is {len(text.encode())} bytes, limit {SKILL_BYTES}")
    head = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
    if not head or head[1] != name:
        errors.append(f"{name}: front matter must be name (matching the folder) and description")
    elif len(head[2]) > DESCRIPTION_CHARS:
        errors.append(f"{name}: description is {len(head[2])} characters, limit {DESCRIPTION_CHARS}")
    for ref in re.findall(r"`(references/[^`]+)`", text):
        if not (path.parent / ref).is_file():
            errors.append(f"{name}: {ref} does not exist")
for path in sorted((ROOT / "projects").glob("*.md")):
    if path.stat().st_size > PROJECT_BYTES:
        errors.append(f"{path.name} is {path.stat().st_size} bytes, limit {PROJECT_BYTES}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("OK")
