#!/usr/bin/env python3
"""Validate built packages in dist/: frontmatter, appendix, required files, no secrets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "dist"
SKILLS_DIR = ROOT / "skills"
REGISTRY = ROOT / "agents.json"


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None)
    if end is None:
        return {}
    data: dict[str, str] = {}
    for raw in lines[1:end]:
        if ":" in raw:
            key, value = raw.split(":", 1)
            data[key.strip()] = value.strip().strip('"')
    return data


def main() -> int:
    if not DIST_DIR.exists():
        print("dist/ is empty; run tools/build.py first", file=sys.stderr)
        return 1

    registry = json.loads(REGISTRY.read_text(encoding="utf-8-sig"))
    problems: list[str] = []
    checked = 0

    for agent in registry["agents"]:
        agent_dir = DIST_DIR / agent["id"]
        if not agent_dir.exists():
            continue
        for pkg in sorted(agent_dir.glob("*")):
            if not pkg.is_dir():
                continue
            checked += 1
            skill_md = pkg / "SKILL.md"
            if not skill_md.exists():
                problems.append(f"{pkg}: missing SKILL.md")
                continue
            text = skill_md.read_text(encoding="utf-8")
            fm = frontmatter(text)
            if not fm.get("name"):
                problems.append(f"{pkg}: frontmatter missing name")
            if not fm.get("description"):
                problems.append(f"{pkg}: frontmatter missing description")
            if fm.get("name") and fm["name"] != pkg.name:
                problems.append(f"{pkg}: frontmatter name '{fm['name']}' != directory '{pkg.name}'")
            for key in agent.get("frontmatter", {}):
                if key not in fm:
                    problems.append(f"{pkg}: frontmatter missing platform field {key}")
            if agent.get("appendix"):
                src_agent = SKILLS_DIR / agent["id"] / pkg.name
                src_common = SKILLS_DIR / "common" / pkg.name
                src = src_agent if src_agent.exists() else src_common
                expects_appendix = (src / "platforms" / agent["appendix"]).exists() if src.exists() else True
                if expects_appendix and "## 平台适配" not in text:
                    problems.append(f"{pkg}: appendix not applied")
            for mapping in agent.get("files", []):
                if not (pkg / mapping["to"]).exists():
                    problems.append(f"{pkg}: missing mapped file {mapping['to']}")
            if (pkg / "config.json").exists():
                problems.append(f"{pkg}: config.json must not be shipped")
            if "api_key" in text and "在这里填令牌" not in text and "YOUR_API" in text:
                problems.append(f"{pkg}: possible hardcoded key in SKILL.md")

    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"FAILED: {len(problems)} problem(s) across {checked} package(s)", file=sys.stderr)
        return 1
    print(f"ok: {checked} package(s) validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
