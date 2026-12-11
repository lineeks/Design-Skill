# Agent install index

Machine-facing install index for this repository. Read it, then act; there is no build step and no appendix.

## Skills

| Skill | Directory |
| --- | --- |
| `lineeks-gpt-image-2` | `skills/lineeks-gpt-image-2` |
| `lineeks-pptx` | `skills/lineeks-pptx` |
| `lineeks-frontend-design` | `skills/lineeks-frontend-design` |
| `lineeks-theme-factory` | `skills/lineeks-theme-factory` |
| `lineeks-pdf` | `skills/lineeks-pdf` |
| `lineeks-canvas-design` | `skills/lineeks-canvas-design` |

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

`all` installs every skill into every platform present on the machine. The scripts copy `skills/<name>/` exactly; they do not rewrite `SKILL.md` or append platform text. A plain `cp -R skills/<name> <target>` is equivalent.

## 4. Verify

- The installed `SKILL.md` is identical to `skills/lineeks-gpt-image-2/SKILL.md`.
- The installed directory has no `config.json`, no `platforms/`, and no `agents/`.
- The script exists at `scripts/generate_image.py`.

## 5. Finish

1. Tell the user where the skill was installed.
2. Remind the user to copy `config.example.json` to `config.json` and fill `api_key`, or export `OPENAI_API_KEY`. The default endpoint is `https://api.openai.com/v1`.
3. Doubao needs a session restart before the skill metadata reloads.

## Target directories

| Platform | Directory |
| --- | --- |
| Claude Code | `~/.claude/skills/<skill>` |
| OpenAI Codex | `~/.codex/skills/<skill>` |
| WorkBuddy | `~/.workbuddy/skills/<skill>` |
| Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\<skill>` |
