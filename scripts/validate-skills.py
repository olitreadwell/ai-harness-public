#!/usr/bin/env python3
"""Validate every skills/<name>/SKILL.md against the Agent Skills spec.

Spec: https://agentskills.io/specification
Run:  python3 scripts/validate-skills.py [--warn-lines N]

Errors exit 1 (the skill would be rejected by a conforming client).
Warnings exit 0 and print, so a long body stays visible without blocking.
"""

import argparse
import re
import sys
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"
SKILL_FILENAME = "SKILL.md"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_PATTERN = re.compile(r"^---\n(.*?)\n---\n", re.S)
BODY_LINE_WARN = 500
DESCRIPTION_MAX = 1024
NAME_MAX = 64
COMPATIBILITY_MAX = 500


def load_frontmatter(skill_file):
    """Return the parsed YAML frontmatter, or None when it is missing."""
    text = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER_PATTERN.match(text)
    if not match:
        return None, text
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML is required: pip install pyyaml")
    try:
        return yaml.safe_load(match.group(1)) or {}, text
    except yaml.YAMLError as exc:
        return {"__yaml_error__": str(exc)}, text


def validate_skill(skill_file, body_line_warn):
    """Return (errors, warnings) for one skill file."""
    skill_dir = skill_file.parent.name
    errors, warnings = [], []
    frontmatter, _ = load_frontmatter(skill_file)

    if frontmatter is None:
        return [f"{skill_dir}: no YAML frontmatter"], warnings
    if "__yaml_error__" in frontmatter:
        return [f"{skill_dir}: frontmatter is not valid YAML: {frontmatter['__yaml_error__']}"], warnings

    name = frontmatter.get("name")
    description = frontmatter.get("description")

    if not isinstance(name, str) or not name:
        errors.append(f"{skill_dir}: 'name' is required and must be a string")
    else:
        if len(name) > NAME_MAX:
            errors.append(f"{skill_dir}: name is {len(name)} characters, limit is {NAME_MAX}")
        if not NAME_PATTERN.match(name):
            errors.append(f"{skill_dir}: name {name!r} must be lowercase letters, digits and single hyphens")
        if name != skill_dir:
            errors.append(f"{skill_dir}: name {name!r} must match the parent directory name")

    if not isinstance(description, str) or not description.strip():
        errors.append(f"{skill_dir}: 'description' is required and must be a non-empty string")
    elif len(description) > DESCRIPTION_MAX:
        errors.append(f"{skill_dir}: description is {len(description)} characters, limit is {DESCRIPTION_MAX}")

    compatibility = frontmatter.get("compatibility")
    if isinstance(compatibility, str) and len(compatibility) > COMPATIBILITY_MAX:
        errors.append(
            f"{skill_dir}: compatibility is {len(compatibility)} characters, limit is {COMPATIBILITY_MAX}"
        )
    if "metadata" in frontmatter and not isinstance(frontmatter["metadata"], dict):
        errors.append(f"{skill_dir}: metadata must be a mapping")

    body_lines = len(skill_file.read_text(encoding="utf-8").splitlines())
    if body_lines > body_line_warn:
        warnings.append(
            f"{skill_dir}: SKILL.md is {body_lines} lines, spec recommends under {body_line_warn}; "
            "move reference material into references/"
        )
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--warn-lines", type=int, default=BODY_LINE_WARN)
    args = parser.parse_args()

    skill_files = sorted(SKILLS_DIR.glob(f"*/{SKILL_FILENAME}"))
    if not skill_files:
        sys.exit(f"no {SKILL_FILENAME} files found under {SKILLS_DIR}")

    all_errors, all_warnings = [], []
    for skill_file in skill_files:
        errors, warnings = validate_skill(skill_file, args.warn_lines)
        all_errors.extend(errors)
        all_warnings.extend(warnings)

    for message in all_warnings:
        print(f"warn: {message}")
    for message in all_errors:
        print(f"error: {message}")

    print(f"checked {len(skill_files)} skills: {len(all_errors)} error(s), {len(all_warnings)} warning(s)")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
