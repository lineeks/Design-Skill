---
name: skill-name
description: Describe what this skill does and when an agent should use it. Include the keywords that should trigger it.
license: Apache-2.0
---

# Skill name

One paragraph on what this skill does, and what it deliberately does not do.

## Scope

- Use when...
- Do not use for...

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 standard library only | The guaranteed path every host can run. |
| 2. Enhanced | A host tool, renderer, or API is available | The optional path that uses the host capability. |
| 3. Fallback | The required capability is missing | What is still delivered, and the blocker to report. Never claim the skipped step ran. |

## Workflow

1. First step.
2. Second step.

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json   # optional
├── references/           # optional, load only when needed
├── assets/               # optional, templates and static resources
└── scripts/              # optional, deterministic code the agent runs
```

## References

Include this section only when `references/` exists. Replace `<file>` with the real ASCII file name, link every file, and do not leave orphans.

| File | Read when | Covers |
| --- | --- | --- |
| `references/<file>.md` | Step 1 | What the file contains |

## Failure modes

| Symptom | Fix |
| --- | --- |
| What the agent sees | What to do instead |
