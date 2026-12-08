# Install skills by copying skills/<name>/ into a platform's skill directory.
# Usage: .\tools\install.ps1 -Agent codex
# The installed directory is an exact copy; no build step, appendix, or rewrite.
param(
  [ValidateSet("doubao", "codex", "claude", "workbuddy", "all")]
  [string]$Agent = "all",
  [string]$Repo = (Split-Path $PSScriptRoot -Parent),
  [switch]$DryRun
)

$targets = @{
  doubao    = "$env:USERPROFILE\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills"
  codex     = "$env:USERPROFILE\.codex\skills"
  claude    = "$env:USERPROFILE\.claude\skills"
  workbuddy = "$env:USERPROFILE\.workbuddy\skills"
}

$agentOrder = @("doubao", "codex", "claude", "workbuddy")
$selected = if ($Agent -eq "all") { $agentOrder } else { @($Agent) }
$skillsRoot = Join-Path $Repo "skills"

$skills = Get-ChildItem $skillsRoot -Directory |
  Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }

foreach ($skill in $skills) {
  foreach ($agentId in $selected) {
    $destRoot = $targets[$agentId]
    if (-not (Test-Path (Split-Path $destRoot))) {
      Write-Host "skip ${agentId}: $destRoot not found (platform not installed here)"
      continue
    }

    $dest = Join-Path $destRoot $skill.Name
    if ($DryRun) {
      Write-Host "would copy skills/$($skill.Name) -> $dest"
      continue
    }

    New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
    if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
    Copy-Item $skill.FullName $dest -Recurse

    # Never ship a local secret or a legacy platform directory.
    foreach ($stale in @("config.json", "platforms", "__pycache__")) {
      $stalePath = Join-Path $dest $stale
      if (Test-Path $stalePath) { Remove-Item $stalePath -Recurse -Force }
    }

    Write-Host "installed skills/$($skill.Name) -> $dest"
  }
}
