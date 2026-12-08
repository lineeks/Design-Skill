#!/usr/bin/env python3
"""Build per-agent skill packages from skills/<scope>/<skill>/.

Scope rules:
  skills/common/<skill>/      -> shipped to every agent
  skills/<agent-id>/<skill>/  -> shipped only to that agent

Layout:
  skills/<scope>/<skill>/              source of truth (neutral, or agent-specific)
  skills/<scope>/<skill>/platforms/    appendix + extra files, applied at build time
  agents.json                          agent registry (frontmatter extras, install paths)
  VERSION                              single source for the package version
  dist/<agent>/<skill>/                generated package
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import _lib


def render_skill_md(source: Path, appendix: Path | None, extras: dict[str, str]) -> str:
    block, body = _lib.split_frontmatter(source.read_text(encoding="utf-8"))
    merged = _lib.parse_frontmatter(block)
    merged.update(extras)
    text = _lib.dump_frontmatter(merged) + "\n\n" + body.rstrip() + "\n"
    if appendix and appendix.exists():
        text += "\n" + appendix.read_text(encoding="utf-8").strip() + "\n"
    return text


def build_skill(
    skill_dir: Path,
    agent: dict,
    ignore: set[str],
    dist_dir: Path,
    version: str,
) -> Path:
    out = dist_dir / agent["id"] / skill_dir.name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    for item in skill_dir.iterdir():
        if item.name in ignore:
            continue
        if item.is_dir():
            shutil.copytree(item, out / item.name)
        else:
            shutil.copy2(item, out / item.name)

    appendix = _lib.appendix_for(skill_dir, agent)
    (out / _lib.SKILL_FILE).write_text(
        render_skill_md(
            skill_dir / _lib.SKILL_FILE,
            appendix,
            _lib.resolve_agent_extras(agent, version),
        ),
        encoding="utf-8",
    )

    platform_dir = skill_dir / "platforms"
    for mapping in agent.get("files", []):
        src = platform_dir / mapping["from"]
        if not src.exists():
            raise FileNotFoundError(f"missing platform file: {src}")
        dest = out / mapping["to"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    return out


def main() -> int:
    registry = _lib.load_registry()
    agents = registry["agents"]
    agent_order = [a["id"] for a in agents]
    ignore = set(registry.get("defaultSkillIgnore", []))
    version = _lib.read_version()

    built = 0
    for scope, skill_dir in _lib.iter_scoped_skills(_lib.SKILLS_DIR, agent_order):
        targets = agents if scope == _lib.COMMON_SCOPE else [a for a in agents if a["id"] == scope]
        for agent in targets:
            out = build_skill(skill_dir, agent, ignore, _lib.DIST_DIR, version)
            print(
                f"{agent['id']:<10} {scope + '/' + skill_dir.name:<34} -> "
                f"{out.relative_to(_lib.ROOT)}"
            )
            built += 1

    if built == 0:
        print("no skills found under skills/", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
