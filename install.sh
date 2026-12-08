#!/usr/bin/env bash
# 直接安装（不构建）：把 skills/ 下的每个 Skill 复制到目标平台目录
# 用法: ./install.sh [doubao|codex|claude|workbuddy|all] [--dry-run]
set -euo pipefail

AGENT="${1:-all}"
DRY=0
[[ "${2:-}" == "--dry-run" ]] && DRY=1

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

declare -A TARGETS=(
  [codex]="$HOME/.codex/skills"
  [claude]="$HOME/.claude/skills"
  [workbuddy]="$HOME/.workbuddy/skills"
)

if [[ "$AGENT" == "doubao" ]]; then
  echo "doubao 平台目录为 Windows 专有路径，请在 Windows 上运行 install.ps1" >&2
  exit 1
fi

agents=()
if [[ "$AGENT" == "all" ]]; then agents=(codex claude workbuddy); else agents=("$AGENT"); fi

for a in "${agents[@]}"; do
  dest="${TARGETS[$a]:-}"
  if [[ -z "$dest" ]]; then echo "unknown agent: $a" >&2; exit 1; fi
  if [[ ! -d "$(dirname "$dest")" ]]; then echo "skip $a: $dest not found"; continue; fi
  for skill in "$REPO"/skills/*/; do
    [[ -f "$skill/SKILL.md" ]] || continue
    name="$(basename "$skill")"
    if [[ $DRY -eq 1 ]]; then
      echo "would copy $name -> $dest/$name"
    else
      mkdir -p "$dest"
      rm -rf "$dest/$name"
      cp -R "$skill" "$dest/$name"
      rm -rf "$dest/$name/platforms"
      echo "installed $name -> $dest/$name"
    fi
  done
done
