#!/usr/bin/env python3
"""Validate skills in skills/ against the Agent Skills standard.

Checks: frontmatter and name rules, standard-only frontmatter fields, ASCII
paths, no committed config.json, no platform-specific directories, SKILL.md
length, and credential-looking literals.
"""

from __future__ import annotations

import sys
from pathlib import Path

import _lib

SKIP_DIRS = {
    ".git",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".vscode",
    "__pycache__",
    "dist",
    "outputs",
    "prompts",
}
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".sh", ".ps1"}
MAX_SKILL_LINES = 500


def check_paths(root: Path) -> list[str]:
    problems: list[str] = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        posix = rel.as_posix()
        try:
            posix.encode("ascii")
        except UnicodeEncodeError:
            problems.append(f"{posix}: file names must be ASCII")
            continue
        if " " in posix:
            problems.append(f"{posix}: file names must not contain spaces")
    return problems


def check_skill(skill_dir: Path) -> list[str]:
    problems: list[str] = []
    rel = skill_dir.relative_to(_lib.ROOT).as_posix()
    skill_md = skill_dir / _lib.SKILL_FILE

    if not skill_md.is_file():
        return [f"{rel}: missing SKILL.md"]

    try:
        frontmatter = _lib.read_frontmatter(skill_md)
    except _lib.SkillFileError as exc:
        return [f"{rel}: {exc}"]

    problems += [f"{rel}: {p}" for p in _lib.validate_skill_name(
        frontmatter.get("name", ""), skill_dir.name
    )]
    problems += [f"{rel}: {p}" for p in _lib.validate_description(
        frontmatter.get("description", "")
    )]
    problems += [f"{rel}: {p}" for p in _lib.validate_frontmatter_keys(frontmatter)]

    if len(skill_md.read_text(encoding="utf-8").splitlines()) > MAX_SKILL_LINES:
        problems.append(f"{rel}: SKILL.md is longer than {MAX_SKILL_LINES} lines")

    if (skill_dir / "config.json").exists():
        problems.append(f"{rel}: config.json must not be committed")
    if (skill_dir / "platforms").exists():
        problems.append(f"{rel}: platform appendices are not allowed; keep SKILL.md portable")
    if (skill_dir / "agents").exists():
        problems.append(f"{rel}: platform metadata is not allowed; use standard resource directories")

    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for hit in _lib.find_secrets(text):
            problems.append(f"{path.relative_to(_lib.ROOT).as_posix()}: possible secret ({hit})")

    return problems


def main() -> int:
    problems = check_paths(_lib.ROOT)

    try:
        _lib.read_version()
    except (OSError, ValueError) as exc:
        problems.append(f"VERSION: {exc}")

    checked = 0
    for skill_dir in _lib.iter_skills():
        checked += 1
        problems += check_skill(skill_dir)

    if checked == 0:
        problems.append("skills/: no skill directories found")

    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"FAILED: {len(problems)} problem(s) across {checked} skill(s)", file=sys.stderr)
        return 1

    print(f"ok: {checked} skill(s) validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
