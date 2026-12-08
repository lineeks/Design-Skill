#!/usr/bin/env python3
"""Shared helpers for the skill build, check and install tools.

Kept dependency-free on purpose: every script here imports this module and runs
on a stock Python 3 without third-party packages.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"
REGISTRY = TOOLS_DIR / "agents.json"
TEMPLATE_DIR = TOOLS_DIR / "template"
VERSION_FILE = ROOT / "VERSION"

COMMON_SCOPE = "common"
SKILL_FILE = "SKILL.md"
VERSION_TOKEN = "$VERSION"

# Lowercase ASCII, hyphen-separated, no leading/trailing/doubled hyphen.
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024

API_KEY_RE = re.compile(r'"api_key"\s*:\s*"([^"]*)"')
SECRET_PATTERNS = (
    ("openai-style key", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}")),
    ("api_key literal", API_KEY_RE),
)
SECRET_PLACEHOLDERS = ("YOUR_API_KEY", "your-api-key", "在这里填令牌", "${")


class SkillFileError(ValueError):
    """Raised when a SKILL.md file cannot be parsed."""


def load_registry(path: Path | None = None) -> dict:
    return json.loads((path or REGISTRY).read_text(encoding="utf-8-sig"))


def read_version(path: Path | None = None) -> str:
    """Read the single source of truth for the package version."""
    version = (path or VERSION_FILE).read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"VERSION must be MAJOR.MINOR.PATCH, got {version!r}")
    return version


def split_frontmatter(text: str) -> tuple[list[str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise SkillFileError("SKILL.md must start with YAML frontmatter")
    end = next((i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None)
    if end is None:
        raise SkillFileError("SKILL.md frontmatter is not closed with ---")
    return lines[1:end], "\n".join(lines[end + 1 :]).lstrip("\n")


def parse_frontmatter(block: list[str]) -> dict[str, str]:
    """Parse flat `key: value` frontmatter. Nested YAML is not supported."""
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


def read_frontmatter(path: Path) -> dict[str, str]:
    block, _ = split_frontmatter(path.read_text(encoding="utf-8"))
    return parse_frontmatter(block)


def resolve_agent_extras(agent: dict, version: str) -> dict[str, str]:
    """Return platform frontmatter extras, substituting the $VERSION token."""
    extras: dict[str, str] = {}
    for key, value in (agent.get("frontmatter") or {}).items():
        resolved = version if value == VERSION_TOKEN else value
        if resolved not in (None, ""):
            extras[key] = resolved
    return extras


def ordered_scopes(agent_ids: list[str]) -> list[str]:
    return [COMMON_SCOPE, *agent_ids]


def iter_scoped_skills(skills_dir: Path, agent_ids: list[str]):
    """Yield (scope, skill_dir), common first, then agent scopes.

    Building/installing in this order lets a platform-specific skill with the
    same name override the common package for that platform.
    """
    ordered = ordered_scopes(agent_ids)
    for scope in ordered:
        scope_dir = skills_dir / scope
        if not scope_dir.is_dir():
            continue
        for skill_dir in sorted(
            p for p in scope_dir.iterdir() if p.is_dir() and (p / SKILL_FILE).exists()
        ):
            yield scope, skill_dir

    known = set(ordered)
    for scope_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        if scope_dir.name not in known:
            print(f"skip unknown scope directory: {scope_dir}", file=sys.stderr)


def appendix_for(skill_dir: Path, agent: dict) -> Path | None:
    name = (agent or {}).get("appendix")
    if not name:
        return None
    path = skill_dir / "platforms" / name
    return path if path.exists() else None


def validate_skill_name(name: str, directory_name: str | None = None) -> list[str]:
    problems: list[str] = []
    if not name:
        return ["frontmatter missing name"]
    if len(name) > MAX_NAME_LENGTH:
        problems.append(f"name is longer than {MAX_NAME_LENGTH} characters")
    if not NAME_RE.fullmatch(name):
        problems.append("name must be lowercase ASCII letters, digits and single hyphens")
    if directory_name is not None and name != directory_name:
        problems.append(f"frontmatter name '{name}' != directory '{directory_name}'")
    return problems


def validate_description(description: str) -> list[str]:
    if not description:
        return ["frontmatter missing description"]
    if len(description) > MAX_DESCRIPTION_LENGTH:
        return [f"description is longer than {MAX_DESCRIPTION_LENGTH} characters"]
    return []


def find_secrets(text: str) -> list[str]:
    """Report credential-looking literals, ignoring documented placeholders."""
    hits: list[str] = []
    for label, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(1) if pattern.groups else match.group(0)
            if not value.strip() or any(marker in value for marker in SECRET_PLACEHOLDERS):
                continue
            hits.append(f"{label}: {value[:8]}...")
    return hits
