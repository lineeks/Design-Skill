#!/usr/bin/env python3
"""Scaffold a new skill directory from tools/template/SKILL.md.

Usage:
  python tools/new-skill.py my-skill
  python tools/new-skill.py card-render --scope doubao --description "Render cards on Doubao."
"""

from __future__ import annotations

import argparse
import re
import sys

import _lib


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new skill from the template.")
    parser.add_argument("name", help="Skill directory name (lowercase, hyphen-separated)")
    parser.add_argument("--scope", default=_lib.COMMON_SCOPE, help="common or an agent id")
    parser.add_argument(
        "--description",
        default="Describe what this skill does and when an agent should use it.",
        help="Frontmatter description; it is the only trigger",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing skill")
    args = parser.parse_args()

    registry = _lib.load_registry()
    scopes = _lib.ordered_scopes([agent["id"] for agent in registry["agents"]])
    if args.scope not in scopes:
        print(
            f"unknown scope '{args.scope}'; choose one of: {', '.join(scopes)}",
            file=sys.stderr,
        )
        return 2

    problems = _lib.validate_skill_name(args.name, args.name)
    problems += _lib.validate_description(args.description)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 2

    skill_dir = _lib.SKILLS_DIR / args.scope / args.name
    if skill_dir.exists() and not args.force:
        print(f"{skill_dir.relative_to(_lib.ROOT)} already exists; pass --force to overwrite",
              file=sys.stderr)
        return 2

    template = (_lib.TEMPLATE_DIR / _lib.SKILL_FILE).read_text(encoding="utf-8")
    text = re.sub(r"(?m)^name:.*$", f"name: {args.name}", template)
    text = re.sub(r"(?m)^description:.*$", f"description: {args.description}", text)
    text = text.replace("# Skill name", f"# {args.name}", 1)

    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / _lib.SKILL_FILE).write_text(text, encoding="utf-8")

    print(f"created {skill_dir.relative_to(_lib.ROOT)}")
    print("next: edit SKILL.md, then run `python tools/build.py && python tools/check.py`")
    if args.scope != _lib.COMMON_SCOPE:
        print(f"note: this skill ships only to '{args.scope}'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
