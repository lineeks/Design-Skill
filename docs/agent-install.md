# Agent install index

Machine-facing install index for this repository. Read it, then act; there is no build step.

## Skills

| Skill | Scope | Directory |
| --- | --- | --- |
| `lineeks-gpt-image-2` | `common` (all platforms) | `skills/common/lineeks-gpt-image-2` |

## 1. Get the repository

```bash
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
```

## 2. Pick the platform

Platform ids: `claude`, `codex`, `workbuddy`, `doubao` (Doubao is Windows-only). Ask the user if unsure.

## 3. Install

```powershell
# Windows
.\tools\install.ps1 -Agent <id>
```

```bash
# macOS / Linux
./tools/install.sh <id>
```

`all` installs every skill into every platform present on the machine. The scripts copy the skill, append `platforms/<id>.appendix.md` to `SKILL.md`, then remove `platforms/`. A plain `cp` does not append the appendix.

## 4. Verify

- The installed `SKILL.md` ends with `## Platform adaptation: <platform>`.
- The installed directory has no `platforms/` and no `config.json`.
- The script exists, for example `scripts/generate_image.py`.

## 5. Finish

1. Tell the user where the skill was installed.
2. Remind the user to copy `config.example.json` to `config.json` and fill `base_url` and `api_key`.
3. Doubao needs a session restart before the skill metadata reloads.

## Target directories

| Platform | Directory |
| --- | --- |
| Claude Code | `~/.claude/skills/<skill>` |
| OpenAI Codex | `~/.codex/skills/<skill>` |
| WorkBuddy | `~/.workbuddy/skills/<skill>` |
| Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\<skill>` |
