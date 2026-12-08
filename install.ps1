# 直接安装（不构建）：按 skills/<scope>/ 的投放规则复制到各平台技能目录
# 顺序固定为 common 先行，平台专属同名 Skill 覆盖 common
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

$agentOrder = @("doubao", "codex", "claude", "workbuddy")
$selected = if ($Agent -eq "all") { $agentOrder } else { @($Agent) }
$scopes = @("common") + $agentOrder

foreach ($scope in $scopes) {
  $scopeDir = Join-Path (Join-Path $Repo "skills") $scope
  if (-not (Test-Path $scopeDir)) { continue }

  $agentsForScope = if ($scope -eq "common") { $selected } else { $selected | Where-Object { $_ -eq $scope } }
  if (-not $agentsForScope) { continue }

  $skills = Get-ChildItem $scopeDir -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }
  foreach ($s in $skills) {
    foreach ($a in $agentsForScope) {
      $dest = $targets[$a]
      if (-not (Test-Path (Split-Path $dest))) {
        Write-Host "skip ${a}: $dest not found (platform not installed here)"
        continue
      }
      $to = Join-Path $dest $s.Name
      if ($DryRun) { Write-Host "would copy $scope/$($s.Name) -> $to"; continue }
      New-Item -ItemType Directory -Force -Path $dest | Out-Null
      if (Test-Path $to) { Remove-Item $to -Recurse -Force }
      Copy-Item $s.FullName $to -Recurse
      Remove-Item (Join-Path $to "platforms") -Recurse -Force -ErrorAction SilentlyContinue
      Write-Host "installed $scope/$($s.Name) -> $to"
    }
  }
}
