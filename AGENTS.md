# AGENTS.md

Machine-facing instructions for any coding agent that clones this repository.

## What this repo is

A collection of design-related agent skills that follow the Agent Skills standard. `skills/<skill-name>/` is the single source of truth and is **directly usable by any compatible client without a build step**. There are no platform scopes, platform copies, or platform appendices.

## Layout

```
skills/<skill-name>/
  SKILL.md              # English; standard frontmatter name + description (+ license, compatibility)
  scripts/              # deterministic code the skill runs
  references/           # optional documentation loaded only when needed
  assets/               # optional templates and static resources
  config.example.json   # optional configuration template

tools/
  _lib.py               # shared frontmatter, name, and secret helpers
  check.py              # validates skills/ against the standard
  new-skill.py          # scaffolds skills/<name>/SKILL.md
  install.ps1 install.sh
  template/SKILL.md     # starting point for a new skill

tests/                  # pytest for the tooling and the image script
VERSION                 # single source of the repository version
```

## Install a skill for your platform

An agent-facing install index lives in [`docs/agent-install.md`](docs/agent-install.md).

Installation is a directory copy: nothing is rewritten and no appendix is appended.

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

Manual equivalent:

```bash
cp -R skills/lineeks-gpt-image-2 ~/.claude/skills/
```

Copy `config.example.json` to `config.json` in the installed directory, or set `OPENAI_API_KEY`, before running the image script.

## Validate

```powershell
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

CI runs the same commands on Ubuntu and Windows, then installs into a fake HOME/USERPROFILE with both installer scripts and verifies that the installed directory is an exact copy with no `config.json`, `platforms/`, or `agents/`.

## Conventions

- Naming rules live in `docs/naming.md` — follow it for directories, files, branches, commits.
- All skill content is English: frontmatter, body, scripts, and comments. Repository documentation may be Chinese or English.
- `SKILL.md` frontmatter uses standard fields only: `name`, `description`, optional `license`, `compatibility`, `metadata`, `allowed-tools`. `name` equals the directory name; `description` is the only trigger.
- Frontmatter is parsed line by line (`key: value`): keep values on one line; nested `metadata` is ignored.
- One skill = one directory. Keep it platform-neutral and choose the richest delivery method the client supports at runtime; do not add platform-specific branches.
- Never commit `config.json` (holds API keys) or generated images.
- Bump `VERSION` and `CHANGELOG.md` together; there is no build step and no version in skill frontmatter.
- Branches: `main` is trunk and the default branch. Cut a short-lived `feat/<topic>` or `fix/<topic>` branch and merge via PR with one collaborator approval and all CI checks green; squash or rebase to keep history linear. Tag `v<VERSION>` on `main`. Never force push.
- Commit messages, PR titles and descriptions, and code comments are English.
