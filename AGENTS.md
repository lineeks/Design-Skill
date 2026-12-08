# AGENTS.md

Machine-facing instructions for any coding agent that clones this repository.

## What this repo is

A collection of design-related agent skills. `skills/<scope>/<skill-name>/` is the single source of truth and is **directly usable by every supported platform without a build step**.

Scope decides who gets it:

- `skills/common/<skill>/` → shipped to every platform
- `skills/<agent-id>/<skill>/` → shipped only to that agent (`doubao`, `codex`, `claude`, `workbuddy`)

A platform-specific skill with the same name **replaces** the common package for that agent. Platform prose differences belong in an appendix, not in a full platform copy.

## Layout

```
skills/common/<skill-name>/
  SKILL.md              # English, platform-neutral; frontmatter name + description (+ license, compatibility)
  agents/openai.yaml    # Codex metadata (harmless elsewhere)
  scripts/              # deterministic code the skill runs
  config.example.json
  platforms/            # per-platform appendix, appended at install time, never shipped

tools/
  _lib.py               # shared registry/frontmatter/name helpers
  build.py check.py install.py new-skill.py
  install.ps1 install.sh
  agents.json           # agent registry: appendix, frontmatter extras, file mappings, install paths
  template/SKILL.md     # starting point for a new skill
tests/                  # pytest for the tooling and the image script
VERSION                 # single source of the package version
```

Never put runtime-required files in `platforms/`: both install paths append the appendix and then strip that directory.

## Install a skill for your platform

An agent-facing install index lives in [`docs/agent-install.md`](docs/agent-install.md).

Direct install copies the skill, appends `platforms/<agent>.appendix.md` to the installed `SKILL.md`, and removes `platforms/`. A manual `cp -R` does not append the appendix.

| Platform | Target directory |
| --- | --- |
| Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills` |
| OpenAI Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| WorkBuddy | `~/.workbuddy/skills` |

One-liners:

```powershell
# Windows
.\tools\install.ps1 -Agent codex            # or claude / workbuddy / doubao / all
.\tools\install.ps1 -Agent all -DryRun
```

```bash
# macOS / Linux (Doubao is Windows-only)
./tools/install.sh codex                    # or claude / workbuddy / all
./tools/install.sh all --dry-run
```

## Enhanced install (optional)

Only needed when a platform wants extra frontmatter fields (WorkBuddy: `version`, `origin`, `display_name`, `description_zh/en`, `visibility`) or a platform appendix baked into `dist/`.

```powershell
python tools/build.py     # -> dist/<agent>/<skill>/, injects version from VERSION
python tools/check.py     # validates source + dist, must run after build
python tools/install.py --agents workbuddy
```

`dist/` is generated output, git-ignored, and never edited by hand. Edit `skills/` and rebuild.

## Validate

```powershell
python tools/build.py
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

CI runs the same four commands on Ubuntu and Windows, then installs into a fake HOME/USERPROFILE with both installer scripts and asserts the appendix landed.

## Conventions

- Naming rules live in `docs/naming.md` — follow it for directories, files, branches, commits.
- File names ASCII; `skills/common/` prose and appendices are English, repository docs may be Chinese.
- `SKILL.md` frontmatter `name` equals the directory name; `description` is the only trigger.
- Frontmatter is parsed line by line (`key: value`): no nested YAML, no multi-line values.
- One skill = one directory; common unless it genuinely only works on one platform.
- Never commit `config.json` (holds API keys), `dist/`, or generated images.
- Bump `VERSION` and `CHANGELOG.md` together; never write a version into `tools/agents.json`.
- Branches: `main` is trunk and the default branch. Cut a short-lived `feat/<topic>` or `fix/<topic>` branch and merge via PR with one collaborator approval and all CI checks green; squash or rebase to keep history linear. `dev` has been deleted. Tag `v<VERSION>` on `main`. Never force push.
