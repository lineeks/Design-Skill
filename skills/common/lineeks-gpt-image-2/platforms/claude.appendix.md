## Platform adaptation: Claude Code

- Install location: `~/.claude/skills/lineeks-gpt-image-2` (Windows: `%USERPROFILE%\.claude\skills\lineeks-gpt-image-2`).
- Only `SKILL.md` plus `scripts/` and `config.example.json` are needed; Claude Code decides whether to load the skill from the description.
- Delivery: write the generated image's absolute path into the reply; copy it into the current working directory with `cp` when the user needs it there. Never inline base64.
- Confirm that `python3` (or `python`) is available before running the script; add `--no-system-proxy` when the machine has no working proxy.
