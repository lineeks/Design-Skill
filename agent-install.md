# Agent install index

This file is an index for agents. Resolve the repository URL yourself, then copy only the requested skill directory. Do not ask the user to run install scripts; none are provided.

## Skills

| Skill | Directory |
| --- | --- |
| `lineeks-gpt-image-2` | `skills/lineeks-gpt-image-2` |
| `lineeks-pptx` | `skills/lineeks-pptx` |
| `lineeks-frontend-design` | `skills/lineeks-frontend-design` |
| `lineeks-theme-factory` | `skills/lineeks-theme-factory` |
| `lineeks-pdf` | `skills/lineeks-pdf` |
| `lineeks-canvas-design` | `skills/lineeks-canvas-design` |
| `lineeks-culture-wall` | `skills/lineeks-culture-wall` |

## Rules

1. Detect or confirm the user's Agent Skills directory.
2. Copy the selected `skills/<name>/` directory there.
3. Preserve `SKILL.md` exactly; do not append platform text.
4. Do not copy a local `config.json`; generate configuration only where the skill requires it.
5. Report the installed absolute path.
