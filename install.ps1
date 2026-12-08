# 直接安装（不构建），把 skills/ 下的每个 Skill 复制到目标平台目录
param(
  [ValidateSet("doubao", "codex", "claude", "workbuddy", "all")]
  [string]$Agent = "all",
  [string]$Repo = $PSScriptRoot,
  [switch]$DryRun
)

$targets = @{
  doubao    = "$env:USERPROFILE\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills"
  codex     = "$env:USERPROFILE\.codex\skills"
  claude    = "$env:USERPROFILE\.claude\skills"
  workbuddy = "$env:USERPROFILE\.workbuddy\skills"
}

$selected = if ($Agent -eq "all") { $targets.Keys } else { @($Agent) }
$skills = Get-ChildItem (Join-Path $Repo "skills") -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }

foreach ($a in $selected) {
  $dest = $targets[$a]
  if (-not (Test-Path (Split-Path $dest))) {
    Write-Host "skip ${a}: $dest not found (platform not installed here)"
    continue
  }
  foreach ($s in $skills) {
    $to = Join-Path $dest $s.Name
    if ($DryRun) { Write-Host "would copy $($s.Name) -> $to"; continue }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    if (Test-Path $to) { Remove-Item $to -Recurse -Force }
    Copy-Item $s.FullName $to -Recurse
    Remove-Item (Join-Path $to "platforms") -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "installed $($s.Name) -> $to"
  }
}
