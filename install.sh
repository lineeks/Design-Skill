#!/usr/bin/env bash
# 直接安装（不构建）：按 skills/<scope>/ 的投放规则复制到各平台技能目录
# scope 为 common 时装到所有平台；scope 为平台 id 时只装该平台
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
  echo "doubao 的目录是 Windows 专有路径，请在 Windows 上运行 install.ps1" >&2
  exit 1
fi

agents=()
if [[ "$AGENT" == "all" ]]; then agents=(codex claude workbuddy); else agents=("$AGENT"); fi

for scope_dir in "$REPO"/skills/*/; do
  [[ -d "$scope_dir" ]] || continue
  scope="$(basename "$scope_dir")"
  for a in "${agents[@]}"; do
    if [[ "$scope" != "common" && "$scope" != "$a" ]]; then continue; fi
    dest="${TARGETS[$a]:-}"
    if [[ -z "$dest" ]]; then echo "unknown agent: $a" >&2; exit 1; fi
    if [[ ! -d "$(dirname "$dest")" ]]; then echo "skip $a: $dest not found"; continue; fi
    for skill in "$scope_dir"*/; do
      [[ -f "$skill/SKILL.md" ]] || continue
      name="$(basename "$skill")"
      if [[ $DRY -eq 1 ]]; then
        echo "would copy $scope/$name -> $dest/$name"
      else
        mkdir -p "$dest"
        rm -rf "$dest/$name"
        cp -R "$skill" "$dest/$name"
        rm -rf "$dest/$name/platforms"
        echo "installed $scope/$name -> $dest/$name"
      fi
    done
  done
done
