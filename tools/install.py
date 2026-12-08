#!/usr/bin/env python3
"""Install built packages into local agent skill directories.

Usage:
  python tools/install.py                      # build then install every agent with a known path
  python tools/install.py --agents codex,doubao
  python tools/install.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "agents.json"
DIST_DIR = ROOT / "dist"


def resolve_install_dir(agent: dict) -> Path | None:
    key = "windows" if os.name == "nt" else "posix"
    raw = (agent.get("install") or {}).get(key, "")
    if not raw:
        return None
    return Path(os.path.expanduser(os.path.expandvars(raw)))


def main() -> int:
    parser = argparse.ArgumentParser(description="Install built skill packages into local agent directories.")
    parser.add_argument("--agents", help="Comma separated agent ids; default: all")
    parser.add_argument("--only-skill", help="Install a single skill by directory name")
    parser.add_argument("--dry-run", action="store_true", help="Print planned actions without writing")
    parser.add_argument("--skip-build", action="store_true", help="Use existing dist/ output")
    args = parser.parse_args()

    if not args.skip_build:
        import build as build_module  # same directory

        rc = build_module.main()
        if rc != 0:
            return rc

    registry = json.loads(REGISTRY.read_text(encoding="utf-8-sig"))
    wanted = {a.strip() for a in args.agents.split(",")} if args.agents else None

    installed = 0
    for agent in registry["agents"]:
        if wanted and agent["id"] not in wanted:
            continue
        target_dir = resolve_install_dir(agent)
        if target_dir is None:
            print(f"skip {agent['id']}: no install path for this platform")
            continue
        packages = sorted((DIST_DIR / agent["id"]).glob("*")) if (DIST_DIR / agent["id"]).exists() else []
        if args.only_skill:
            packages = [p for p in packages if p.name == args.only_skill]
        if not packages:
            print(f"skip {agent['id']}: no built package in dist/{agent['id']}")
            continue
        for pkg in packages:
            dest = target_dir / pkg.name
            if args.dry_run:
                print(f"would install {pkg.relative_to(ROOT)} -> {dest}")
                installed += 1
                continue
            target_dir.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(pkg, dest)
            print(f"installed {pkg.relative_to(ROOT)} -> {dest}")
            installed += 1

    if args.dry_run:
        print(f"dry run: {installed} package(s) planned")
    else:
        print(f"done: {installed} package(s) installed")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
