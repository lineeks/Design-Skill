#!/usr/bin/env python3
"""Validate skills in skills/ against the Agent Skills standard.

Checks: frontmatter and name rules, standard-only frontmatter fields, ASCII
paths, no committed config.json, no platform-specific directories, SKILL.md
structure (capability tiers and reference index), SKILL.md length,
credential-looking literals, and catalog/docs consistency.
"""

from __future__ import annotations

import re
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
# SKILL.md is an index: keep it short and move long material into references/.
MAX_SKILL_LINES = 200

CAPABILITY_HEADING = "## Capability tiers"
REFERENCES_HEADING = "## References"
REFERENCE_PATH_RE = re.compile(r"references/[A-Za-z0-9._/-]+")
CATALOG_FILES = ("README.md", "README-EN.md", "agent-install.md")
DETAIL_LINK_RE = re.compile(r"docs/skills/([a-z0-9-]+)\.md")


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


def check_skill_body(skill_dir: Path, text: str, label: str) -> list[str]:
    """Check the required sections and the references/ index of a SKILL.md."""
    problems: list[str] = []
    headings = {line.strip() for line in text.splitlines()}
    if CAPABILITY_HEADING not in headings:
        problems.append(f"{label}: SKILL.md must include a '{CAPABILITY_HEADING}' section")

    ref_dir = skill_dir / "references"
    on_disk = (
        {p.relative_to(skill_dir).as_posix() for p in ref_dir.rglob("*") if p.is_file()}
        if ref_dir.is_dir()
        else set()
    )
    linked = {m.group(0).rstrip(".") for m in REFERENCE_PATH_RE.finditer(text)}

    if on_disk and REFERENCES_HEADING not in headings:
        problems.append(f"{label}: SKILL.md must include a '{REFERENCES_HEADING}' index")

    for path in sorted(linked - on_disk):
        problems.append(f"{label}: SKILL.md mentions missing file '{path}'")
    for path in sorted(on_disk - linked):
        problems.append(f"{label}: {path} is not listed in SKILL.md")
    return problems


def check_catalog(root: Path, skill_names: list[str]) -> list[str]:
    """Check that entry docs and per-skill detail pages match skills/."""
    problems: list[str] = []
    names = set(skill_names)

    for filename in CATALOG_FILES:
        path = root / filename
        if not path.is_file():
            problems.append(f"{filename}: missing catalog file")
            continue
        text = path.read_text(encoding="utf-8")
        for name in skill_names:
            if name not in text:
                problems.append(f"{filename}: skill '{name}' is not listed")
        if filename.startswith("README"):
            for target in sorted(set(DETAIL_LINK_RE.findall(text))):
                if target not in names:
                    problems.append(
                        f"{filename}: links to unknown detail page docs/skills/{target}.md"
                    )

    detail_dir = root / "docs" / "skills"
    pages = {p.stem for p in detail_dir.glob("*.md")} if detail_dir.is_dir() else set()

    for name in sorted(names - pages):
        problems.append(f"docs/skills/{name}.md: missing detail page for skill '{name}'")
    for orphan in sorted(pages - names):
        problems.append(f"docs/skills/{orphan}.md: no matching skill directory")
    for name in sorted(names & pages):
        text = (detail_dir / f"{name}.md").read_text(encoding="utf-8")
        link = f"skills/{name}/SKILL.md"
        if link not in text:
            problems.append(f"docs/skills/{name}.md: must link to {link}")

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

    text = skill_md.read_text(encoding="utf-8")
    if len(text.splitlines()) > MAX_SKILL_LINES:
        problems.append(f"{rel}: SKILL.md is longer than {MAX_SKILL_LINES} lines")
    problems += check_skill_body(skill_dir, text, rel)

    if (skill_dir / "config.json").exists():
        problems.append(f"{rel}: config.json must not be committed")
    if (skill_dir / "platforms").exists():
        problems.append(f"{rel}: platform appendices are not allowed; keep SKILL.md portable")
    if (skill_dir / "agents").exists():
        problems.append(f"{rel}: platform metadata is not allowed; use standard resource directories")

    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        file_text = path.read_text(encoding="utf-8", errors="replace")
        for hit in _lib.find_secrets(file_text):
            problems.append(f"{path.relative_to(_lib.ROOT).as_posix()}: possible secret ({hit})")

    return problems


def main() -> int:
    problems = check_paths(_lib.ROOT)

    try:
        _lib.read_version()
    except (OSError, ValueError) as exc:
        problems.append(f"VERSION: {exc}")

    skill_names: list[str] = []
    for skill_dir in _lib.iter_skills():
        skill_names.append(skill_dir.name)
        problems += check_skill(skill_dir)

    if not skill_names:
        problems.append("skills/: no skill directories found")
    else:
        problems += check_catalog(_lib.ROOT, skill_names)

    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"FAILED: {len(problems)} problem(s) across {len(skill_names)} skill(s)", file=sys.stderr)
        return 1

    print(f"ok: {len(skill_names)} skill(s) validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())