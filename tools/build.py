#!/usr/bin/env python3
"""Build per-agent skill packages from skills/<scope>/<skill>/.

Scope rules:
  skills/common/<skill>/      -> shipped to every agent
  skills/<agent-id>/<skill>/  -> shipped only to that agent

Layout:
  skills/<scope>/<skill>/              source of truth (neutral, or agent-specific)
  skills/<scope>/<skill>/platforms/    appendix + extra files, applied at build time
  agents.json                          agent registry (frontmatter extras, install paths)
  dist/<agent>/<skill>/                generated package
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"
REGISTRY = ROOT / "agents.json"
COMMON_SCOPE = "common"


def load_registry() -> dict:
    return json.loads(REGISTRY.read_text(encoding="utf-8-sig"))


def split_frontmatter(text: str) -> tuple[list[str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = next((i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None)
    if end is None:
        raise ValueError("SKILL.md frontmatter is not closed with ---")
    return lines[1:end], "\n".join(lines[end + 1 :]).lstrip("\n")


def parse_frontmatter(block: list[str]) -> dict[str, str]:
    data: dict[str, str] = {}
    for raw in block:
        if not raw.strip() or raw.lstrip().startswith("#") or ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        data[key.strip()] = value.strip().strip('"')
    return data


def dump_frontmatter(data: dict[str, str]) -> str:
    out = ["---"]
    for key, value in data.items():
        escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'{key}: "{escaped}"')
    out.append("---")
    return "\n".join(out)


def render_skill_md(source: Path, appendix: Path | None, extras: dict[str, str]) -> str:
    block, body = split_frontmatter(source.read_text(encoding="utf-8"))
    merged = parse_frontmatter(block)
    merged.update({k: v for k, v in extras.items() if v not in (None, "")})
    text = dump_frontmatter(merged) + "\n\n" + body.rstrip() + "\n"
    if appendix and appendix.exists():
        text += "\n" + appendix.read_text(encoding="utf-8").strip() + "\n"
    return text


def build_skill(skill_dir: Path, agent: dict, ignore: set[str]) -> Path:
    out = DIST_DIR / agent["id"] / skill_dir.name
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

    platform_dir = skill_dir / "platforms"
    appendix = platform_dir / agent["appendix"] if agent.get("appendix") else None
    (out / "SKILL.md").write_text(
        render_skill_md(skill_dir / "SKILL.md", appendix, dict(agent.get("frontmatter", {}))),
        encoding="utf-8",
    )

    for mapping in agent.get("files", []):
        src = platform_dir / mapping["from"]
        if not src.exists():
            raise FileNotFoundError(f"missing platform file: {src}")
        dest = out / mapping["to"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    return out


def iter_scoped_skills(agent_ids: list[str]):
    """Yield (scope, skill_dir). Order is fixed: common first, then agent dirs.

    Building in this order means a platform-specific skill with the same name
    overwrites the common one in that platform's dist package.
    """
    ordered = [COMMON_SCOPE] + list(agent_ids)
    for scope in ordered:
        scope_dir = SKILLS_DIR / scope
        if not scope_dir.is_dir():
            continue
        for skill_dir in sorted(p for p in scope_dir.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
            yield scope, skill_dir

    known = set(ordered)
    for scope_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        if scope_dir.name not in known:
            print(f"skip unknown scope directory: skills/{scope_dir.name}", file=sys.stderr)


def main() -> int:
    registry = load_registry()
    agents = registry["agents"]
    agent_order = [a["id"] for a in agents]
    agent_ids = set(agent_order)
    ignore = set(registry.get("defaultSkillIgnore", []))

    built = 0
    for scope, skill_dir in iter_scoped_skills(agent_order):
        targets = agents if scope == COMMON_SCOPE else [a for a in agents if a["id"] == scope]
        for agent in targets:
            out = build_skill(skill_dir, agent, ignore)
            print(f"{agent['id']:<10} {scope + '/' + skill_dir.name:<34} -> {out.relative_to(ROOT)}")
            built += 1

    if built == 0:
        print("no skills found under skills/", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
