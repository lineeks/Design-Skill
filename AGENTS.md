# AGENTS.md

Machine-facing instructions for any coding agent that clones this repository.

## What this repo is

A collection of design-related agent skills that follow the Agent Skills standard. `skills/<skill-name>/` is the single source of truth and is **directly usable by any compatible client without a build step**. There are no platform scopes, platform copies, platform appendices, or installer scripts.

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
  template/SKILL.md     # starting point for a new skill

tests/                  # pytest for the tooling and skill scripts
VERSION                 # single source of the repository version
agent-install.md        # root-level skill index for agents
```

## Install a skill for your platform

The agent-facing index lives in [`agent-install.md`](agent-install.md).

Installation is a directory copy: detect or confirm the platform's skills directory, copy only the requested `skills/<name>/` there, preserve `SKILL.md` exactly, and do not append platform text. Do not ask the user to run an installer script; this repository does not provide one.

| Platform | Target directory |
| --- | --- |
| Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills` |
| OpenAI Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| WorkBuddy | `~/.workbuddy/skills` |

Copy `config.example.json` to `config.json` in the installed directory, or set `OPENAI_API_KEY`, only where the skill requires it.

## Validate

```powershell
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

CI runs the same commands on Ubuntu and Windows with Python 3.10/3.13.

## Conventions

- Naming rules live in `docs/naming.md` — follow it for directories, files, branches, commits.
- All skill content is English: frontmatter, body, scripts, and comments. Repository documentation may be Chinese or English.
- `SKILL.md` frontmatter uses standard fields only: `name`, `description`, optional `license`, `compatibility`, `metadata`, `allowed-tools`. `name` equals the directory name; `description` is the only trigger.
- Frontmatter is parsed line by line (`key: value`): keep values on one line; nested `metadata` is ignored.
- `SKILL.md` is a short index (max 200 lines). It must include a `## Capability tiers` table (Core / Enhanced / Fallback) and, when `references/` exists, a `## References` table that links every reference file. `tools/check.py` enforces both; long material belongs in `references/`.
- One skill = one directory. Keep it platform-neutral and choose the richest delivery method the client supports at runtime; do not add platform-specific branches.
- Never commit `config.json` (holds API keys) or generated images.
- `tools/check.py` also verifies that `README.md`, `README-EN.md`, `agent-install.md`, and `docs/skills/<name>.md` stay in sync with `skills/` (no missing, stale, or dead entries).
- Bump `VERSION` and `CHANGELOG.md` together; there is no build step and no version in skill frontmatter.
- Branches: `main` is trunk and the default branch. Cut a short-lived `feat/<topic>` or `fix/<topic>` branch and merge via PR with one collaborator approval and all CI checks green; squash or rebase to keep history linear. Tag `v<VERSION>` on `main`. Never force push.
- Commit messages, PR titles and descriptions, and code comments are English.
