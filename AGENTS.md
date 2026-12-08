# AGENTS.md

Machine-facing instructions for any coding agent that clones this repository.

## What this repo is

A collection of design-related agent skills. `skills/<scope>/<skill-name>/` is the single source of truth and is **directly usable by every supported platform without a build step**.

Scope decides who gets it:

- `skills/common/<skill>/` → shipped to every platform
- `skills/<agent-id>/<skill>/` → shipped only to that agent (`doubao`, `codex`, `claude`, `workbuddy`)

## Layout

```
skills/common/<skill-name>/
  SKILL.md          # frontmatter: name + description (+ optional platform metadata)
  agents/openai.yaml# Codex metadata (harmless elsewhere)
  scripts/          # deterministic code the skill runs
  config.example.json
  platforms/        # OPTIONAL per-platform appendix, only used by enhanced build
tools/              # optional build/install/check pipeline
```

Never put runtime-required files in `platforms/`: direct install strips that directory.

## Install a skill for your platform

Copy the skill directory as-is; no transformation required.

| Platform | Target directory |
| --- | --- |
| Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills` |
| OpenAI Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| WorkBuddy | `~/.workbuddy/skills` |

One-liners:

```powershell
# Windows
.\install.ps1 -Agent codex            # or claude / workbuddy / doubao / all
.\install.ps1 -Agent all -DryRun
```

```bash
# macOS / Linux
./install.sh codex                    # or claude / workbuddy / all
./install.sh all --dry-run
```

Manual equivalent:

```bash
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git /tmp/lds
cp -R /tmp/lds/skills/common/* ~/.claude/skills/   # common 之外只有对应平台目录
```

## Enhanced install (optional)

Only needed when a platform wants extra frontmatter fields (WorkBuddy: `version`, `origin`, `display_name`, `description_zh/en`, `visibility`) or a platform appendix appended to `SKILL.md`.

```powershell
python tools/build.py     # -> dist/<agent>/<skill>/
python tools/check.py
python tools/install.py --agents workbuddy
```

`dist/` is generated output, git-ignored, and never edited by hand. Edit `skills/` and rebuild.

## Conventions

- Naming rules live in `docs/naming.md` — follow it for directories, files, branches, commits.
- File names ASCII; prose may be Chinese.
- One skill = one directory under `skills/<scope>/`; its frontmatter `name` equals the directory name.
- Put a skill in `skills/common/` unless it genuinely only works on one platform; platform-specific copies belong in `skills/<agent-id>/` and override the common version for that agent (common is installed first).
- Platform prose differences go in `platforms/<agent>.appendix.md`, never as inline `if platform` branches in `SKILL.md`.
- Never commit `config.json` (holds API keys) or generated images.
- Branches: `dev` for ongoing work, `main` for releases with tags. Do not force push.
