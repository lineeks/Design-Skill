# 直接安装（不构建）：按 skills/<scope>/ 的投放规则复制到各平台技能目录
# 用法: .\tools\install.ps1 -Agent codex
# 顺序固定为 common 先行，平台专属同名 Skill 覆盖 common
# 复制后会把 platforms/<agent>.appendix.md 追加到已安装的 SKILL.md，再删除 platforms/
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
$scopes = @("common") + $agentOrder
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Add-Appendix {
  param([string]$SkillDir, [string]$AgentId, [string]$Dest)

  $appendix = Join-Path (Join-Path $SkillDir "platforms") "$AgentId.appendix.md"
  if (-not (Test-Path $appendix)) { return $false }

  $text = [System.IO.File]::ReadAllText($appendix).TrimEnd()
  $skillMd = Join-Path $Dest "SKILL.md"
  [System.IO.File]::AppendAllText($skillMd, "`n" + $text + "`n", $utf8NoBom)
  return $true
}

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
      $appendixPath = Join-Path (Join-Path $s.FullName "platforms") "$a.appendix.md"
      if ($DryRun) {
        $suffix = if (Test-Path $appendixPath) { " (+ $a.appendix.md)" } else { "" }
        Write-Host "would copy $scope/$($s.Name) -> $to$suffix"
        continue
      }
      New-Item -ItemType Directory -Force -Path $dest | Out-Null
      if (Test-Path $to) { Remove-Item $to -Recurse -Force }
      Copy-Item $s.FullName $to -Recurse
      Add-Appendix -SkillDir $s.FullName -AgentId $a -Dest $to | Out-Null
      Remove-Item (Join-Path $to "platforms") -Recurse -Force -ErrorAction SilentlyContinue
      Write-Host "installed $scope/$($s.Name) -> $to"
    }
  }
}
