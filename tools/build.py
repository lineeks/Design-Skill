#!/usr/bin/env python3
"""Build per-agent skill packages from the shared sources under skills/.

Layout:
  skills/<skill>/                 platform-neutral source of truth
  skills/<skill>/platforms/       per-agent fragments (appendix + extra files)
  agents.json                     agent registry (frontmatter extras, file mappings, install paths)
  dist/<agent>/<skill>/           generated package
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
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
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
    name = skill_dir.name
    out = DIST_DIR / agent["id"] / name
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
    extras = dict(agent.get("frontmatter", {}))
    (out / "SKILL.md").write_text(render_skill_md(skill_dir / "SKILL.md", appendix, extras), encoding="utf-8")

    for mapping in agent.get("files", []):
        src = platform_dir / mapping["from"]
        if not src.exists():
            raise FileNotFoundError(f"missing platform file: {src}")
        dest = out / mapping["to"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    return out


def main() -> int:
    registry = load_registry()
    ignore = set(registry.get("defaultSkillIgnore", []))

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skill_dirs:
        print("no skills found under skills/", file=sys.stderr)
        return 1

    for skill_dir in skill_dirs:
        for agent in registry["agents"]:
            out = build_skill(skill_dir, agent, ignore)
            print(f"{agent['id']:<10} {skill_dir.name:<24} -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
