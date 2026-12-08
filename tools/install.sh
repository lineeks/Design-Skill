#!/usr/bin/env bash
# Install skills by copying skills/<name>/ into a platform's skill directory.
# Usage: ./tools/install.sh [codex|claude|workbuddy|all] [--dry-run]
# The installed directory is an exact copy; no build step, appendix, or rewrite.
set -euo pipefail

AGENT="${1:-all}"
DRY=0
if [[ "${2:-}" == "--dry-run" ]]; then DRY=1; fi

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

declare -A TARGETS=(
  [codex]="$HOME/.codex/skills"
  [claude]="$HOME/.claude/skills"
  [workbuddy]="$HOME/.workbuddy/skills"
)

if [[ "$AGENT" == "doubao" ]]; then
  echo "doubao uses a Windows-only directory; run tools/install.ps1 on Windows" >&2
  exit 1
fi

agents=()
if [[ "$AGENT" == "all" ]]; then agents=(codex claude workbuddy); else agents=("$AGENT"); fi

for skill_path in "$REPO/skills"/*/; do
  [[ -f "$skill_path/SKILL.md" ]] || continue
  name="$(basename "$skill_path")"
  for a in "${agents[@]}"; do
    dest="${TARGETS[$a]:-}"
    if [[ -z "$dest" ]]; then echo "unknown agent: $a" >&2; exit 1; fi
    if [[ ! -d "$(dirname "$dest")" ]]; then echo "skip $a: $dest not found"; continue; fi
    if [[ $DRY -eq 1 ]]; then
      echo "would copy skills/$name -> $dest/$name"
    else
      mkdir -p "$dest"
      rm -rf "$dest/$name"
      cp -R "$skill_path" "$dest/$name"
      # Never ship a local secret or a legacy platform directory.
      rm -rf "$dest/$name/config.json" "$dest/$name/platforms" "$dest/$name/__pycache__"
      echo "installed skills/$name -> $dest/$name"
    fi
  done
done
