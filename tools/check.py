#!/usr/bin/env python3
"""Validate source skills and built packages in dist/.

Source checks: SKILL.md frontmatter and name rules, ASCII paths, unknown
appendix targets, committed config.json, credential-looking literals.

Built package checks: version and platform frontmatter, applied appendix,
mapped files, no config.json, no secrets.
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


def check_sources(agent_ids: list[str]) -> tuple[list[str], int]:
    problems: list[str] = []
    checked = 0
    for _scope, skill_dir in _lib.iter_scoped_skills(_lib.SKILLS_DIR, agent_ids):
        checked += 1
        rel = skill_dir.relative_to(_lib.ROOT).as_posix()
        try:
            frontmatter = _lib.read_frontmatter(skill_dir / _lib.SKILL_FILE)
        except _lib.SkillFileError as exc:
            problems.append(f"{rel}: {exc}")
            continue

        problems += [f"{rel}: {p}" for p in _lib.validate_skill_name(
            frontmatter.get("name", ""), skill_dir.name
        )]
        problems += [f"{rel}: {p}" for p in _lib.validate_description(
            frontmatter.get("description", "")
        )]

        if (skill_dir / "config.json").exists():
            problems.append(f"{rel}: config.json must not be committed")

        platform_dir = skill_dir / "platforms"
        if platform_dir.is_dir():
            for appendix in sorted(platform_dir.glob("*.appendix.md")):
                agent_id = appendix.name.removesuffix(".appendix.md")
                if agent_id not in agent_ids:
                    problems.append(f"{rel}: appendix for unknown agent '{agent_id}'")

        for path in sorted(skill_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for hit in _lib.find_secrets(text):
                problems.append(f"{path.relative_to(_lib.ROOT).as_posix()}: possible secret ({hit})")

    return problems, checked


def source_for_package(agent_id: str, package_name: str) -> Path | None:
    """Mirror build order: a platform-specific skill overrides the common one."""
    agent_source = _lib.SKILLS_DIR / agent_id / package_name
    if agent_source.exists():
        return agent_source
    common_source = _lib.SKILLS_DIR / _lib.COMMON_SCOPE / package_name
    return common_source if common_source.exists() else None


def check_packages(agents: list[dict], version: str) -> tuple[list[str], int]:
    problems: list[str] = []
    checked = 0

    for agent in agents:
        agent_dir = _lib.DIST_DIR / agent["id"]
        if not agent_dir.exists():
            continue
        for package in sorted(agent_dir.glob("*")):
            if not package.is_dir():
                continue
            checked += 1
            skill_md = package / _lib.SKILL_FILE
            if not skill_md.exists():
                problems.append(f"{package}: missing SKILL.md")
                continue

            text = skill_md.read_text(encoding="utf-8")
            try:
                frontmatter = _lib.read_frontmatter(skill_md)
            except _lib.SkillFileError as exc:
                problems.append(f"{package}: {exc}")
                continue

            problems += [f"{package}: {p}" for p in _lib.validate_skill_name(
                frontmatter.get("name", ""), package.name
            )]
            problems += [f"{package}: {p}" for p in _lib.validate_description(
                frontmatter.get("description", "")
            )]

            for key in (agent.get("frontmatter") or {}):
                if key not in frontmatter:
                    problems.append(f"{package}: frontmatter missing platform field {key}")
            if (agent.get("frontmatter") or {}).get("version") == _lib.VERSION_TOKEN:
                if frontmatter.get("version") != version:
                    problems.append(
                        f"{package}: version {frontmatter.get('version')!r} != VERSION {version!r}"
                    )
            if _lib.VERSION_TOKEN in text:
                problems.append(f"{package}: unresolved {_lib.VERSION_TOKEN} token")

            source = source_for_package(agent["id"], package.name)
            appendix = _lib.appendix_for(source, agent) if source else None
            if appendix:
                marker = next(
                    (line.strip() for line in appendix.read_text(encoding="utf-8").splitlines()
                     if line.strip()),
                    "",
                )
                if marker and marker not in text:
                    problems.append(f"{package}: appendix not applied")

            for mapping in agent.get("files", []):
                if not (package / mapping["to"]).exists():
                    problems.append(f"{package}: missing mapped file {mapping['to']}")

            if (package / "config.json").exists():
                problems.append(f"{package}: config.json must not be shipped")

            for hit in _lib.find_secrets(text):
                problems.append(f"{package}: possible secret ({hit})")

    return problems, checked


def main() -> int:
    if not _lib.DIST_DIR.exists():
        print("dist/ is empty; run tools/build.py first", file=sys.stderr)
        return 1

    registry = _lib.load_registry()
    agents = registry["agents"]
    agent_ids = [a["id"] for a in agents]
    version = _lib.read_version()

    problems = check_paths(_lib.ROOT)
    source_problems, source_count = check_sources(agent_ids)
    package_problems, package_count = check_packages(agents, version)
    problems += source_problems
    problems += package_problems

    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(
            f"FAILED: {len(problems)} problem(s) across {source_count} skill(s) "
            f"and {package_count} package(s)",
            file=sys.stderr,
        )
        return 1

    print(f"ok: {source_count} skill(s) and {package_count} package(s) validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
