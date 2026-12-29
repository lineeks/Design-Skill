---
name: lineeks-theme-factory
description: Create, validate, preview, and export reusable color and typography themes for slides, web pages, documents, and visual artifacts. Use when a user asks for a theme, palette, font pairing, design tokens, or consistent styling across deliverables; do not use for generating images or editing a single file's layout.
license: Apache-2.0
---

# lineeks-theme-factory

Maintain one reusable theme across multiple artifacts. A theme is a small JSON file with named colors, font roles, and optional notes. This skill provides ten presets, a validator, an HTML preview generator, and token export; all scripts use only the Python standard library.

## Scope

- Use when the user asks for a palette, font pairing, theme, visual identity, design tokens, or consistent styling across slides, pages, documents, or images.
- Do not use for image generation, slide layout editing, or single-file micro-copy changes. Hand the chosen theme to the relevant skill after selection.
- Never claim a theme is accessible until contrast has been checked. A preview is a decision aid, not proof.
- Preserve an explicit brand palette. Generated themes are proposals for review, not replacements without confirmation.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 standard library only | `theme_cli.py` list, validate, export (CSS or JSON), and preview HTML generation using the ten presets |
| 2. Enhanced | The host can open or screenshot HTML and the preview fonts are installed | Visual review of the generated preview with accurate font rendering |
| 3. Fallback | No preview capability is available | Deliver the theme JSON or tokens with contrast results and state that the preview was not visually reviewed |

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── assets/themes/*.json       # ten presets
├── references/theme-schema.md
└── scripts/
    ├── theme_cli.py           # list, validate, export, preview
    └── theme-showcase.html    # generated locally, never committed
```

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/theme-schema.md`](references/theme-schema.md) | Drafting or fixing a custom theme | Theme JSON structure, color roles, font roles, contrast contract, and export formats |

## Configuration

Copy `config.example.json` to `config.json` only if you need different thresholds or output paths.

```json
{
  "min_text_contrast": 4.5,
  "min_large_text_contrast": 3.0,
  "default_theme": "assets/themes/ocean-depths.json",
  "showcase_output": "outputs/theme-showcase.html",
  "token_output": "outputs/tokens.css"
}
```

## Workflow

1. **Understand the destination.** Ask or infer which artifacts will use the theme, the audience, and any brand or platform constraints.
2. **Pick a starting point.** Run `python scripts/theme_cli.py list`. Show the names and one-line character of the presets. If none fit, draft a custom theme from the brief.
3. **Choose with the user.** When several themes are plausible, ask for an explicit choice. Generate a preview if the user wants to see them together:
   `python scripts/theme_cli.py preview --output <showcase.html>`.
4. **Validate.** Run `python scripts/theme_cli.py validate <theme.json>`. Fix every color, font, and contrast error before applying.
5. **Export.** Use the format the receiving artifact needs:
   - CSS custom properties: `python scripts/theme_cli.py export <theme.json> --format css --output <tokens.css>`
   - JSON tokens: `python scripts/theme_cli.py export <theme.json> --format json --output <tokens.json>`
6. **Apply consistently.** Map semantic roles to the destination's slots: background, surface, text, muted text, primary action, accent, and inverse text. Do not recolor individual elements ad hoc.
7. **Report.** State the theme name, where the token file was saved, and any contrast warnings that remain.

## Theme rules

- Choose a palette tied to the subject. A palette that would fit any unrelated product is not specific enough.
- Use one dominant color, one or two supporting colors, and one sharp accent. Do not weight all colors equally.
- Name colors by role (`bg`, `surface`, `text`, `muted`, `accent`, `accent2`, `inverse`), not by appearance when possible.
- Use one or two typefaces with clearly distinct roles. Prefer widely available families when text fit or offline rendering matters.
- Keep body text at 4.5:1 or higher against its declared background. Large display text needs at least 3:1.
- Do not use pure black or pure white by reflex. Pick values that support the mood and still pass contrast.
- A custom theme must differ from presets in more than a swapped accent; rethink the palette and type pairing together.

## Scripts

```bash
python scripts/theme_cli.py list
python scripts/theme_cli.py validate assets/themes/ocean-depths.json
python scripts/theme_cli.py preview --output outputs/theme-showcase.html
python scripts/theme_cli.py export assets/themes/ocean-depths.json --format css --output outputs/tokens.css
python scripts/theme_cli.py export assets/themes/ocean-depths.json --format json --output outputs/tokens.json
```

The preview command writes a self-contained HTML file. Open it with any viewer or hand its absolute path to the platform's preview capability. Do not commit generated previews or token files.

## Failure modes

| Symptom | Fix |
| --- | --- |
| `invalid color` | Use six-digit hex without `#`; alpha belongs in a separate token. |
| `contrast below threshold` | Change the paired text or background role; do not lower the threshold. |
| `unknown role` | Check [`references/theme-schema.md`](references/theme-schema.md) and use semantic role names. |
| All presets feel generic | Draft a custom theme from the subject's materials, industry, or audience; ask for confirmation. |
| A preview font does not exist locally | CSS falls back to the declared generic family; note the substitution before applying the theme. |
