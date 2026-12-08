#!/usr/bin/env python3
"""Shared helpers for the repository's skill validation and scaffolding tools.

Kept dependency-free on purpose: every script here imports this module and runs
on a stock Python 3 without third-party packages.
"""

from __future__ import annotations

import re
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
SKILLS_DIR = ROOT / "skills"
TEMPLATE_DIR = TOOLS_DIR / "template"
VERSION_FILE = ROOT / "VERSION"

SKILL_FILE = "SKILL.md"

# Agent Skills standard frontmatter fields. Platform-specific fields are not
# accepted; a skill directory must stay portable across clients.
ALLOWED_FRONTMATTER_KEYS = frozenset(
    {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
)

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


def read_version(path: Path | None = None) -> str:
    """Read the single source of truth for the repository version."""
    version = (path or VERSION_FILE).read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"VERSION must be MAJOR.MINOR.PATCH, got {version!r}")
    return version


def iter_skills(skills_dir: Path | None = None):
    """Yield skill directories directly under skills/, sorted by name."""
    base = skills_dir or SKILLS_DIR
    if not base.is_dir():
        return
    for path in sorted(base.iterdir()):
        if path.is_dir() and not path.name.startswith("."):
            yield path


def split_frontmatter(text: str) -> tuple[list[str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise SkillFileError("SKILL.md must start with YAML frontmatter")
    end = next((i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None)
    if end is None:
        raise SkillFileError("SKILL.md frontmatter is not closed with ---")
    return lines[1:end], "\n".join(lines[end + 1 :]).lstrip("\n")


def parse_frontmatter(block: list[str]) -> dict[str, str]:
    """Parse top-level flat `key: value` frontmatter.

    Nested YAML (such as a `metadata:` map) is ignored because this repository
    only reads the standard scalar fields. Values are not full YAML: keep them
    on one line.
    """
    data: dict[str, str] = {}
    for raw in block:
        if not raw.strip() or raw.lstrip().startswith("#") or ":" not in raw:
            continue
        if raw[:1].isspace():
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


def validate_frontmatter_keys(frontmatter: dict[str, str]) -> list[str]:
    return [
        f"non-standard frontmatter field '{key}'"
        for key in frontmatter
        if key not in ALLOWED_FRONTMATTER_KEYS
    ]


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
