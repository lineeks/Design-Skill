---
name: lineeks-pptx
description: Create, edit, inspect, and quality-check PowerPoint decks (.pptx/.potx) with structured slides, theme-aware layouts, speaker notes, and visual QA. Use for any slide deck, pitch deck, presentation, template, or .pptx/.potx file task; do not use for flat images or non-PowerPoint documents.
license: Apache-2.0
---

# lineeks-pptx

Build and maintain presentation files that open cleanly, carry a coherent visual system, and survive real editing. A `.pptx` is a ZIP package of XML parts; this skill uses standard-library scripts for deterministic work and treats external office suites, renderers, or template libraries as optional enhancers.

## Scope

- Use when the user mentions a deck, slides, a presentation, a pitch, a template, or a `.pptx` / `.potx` filename, as input or output.
- Do not use for a flat image, a PDF-only deliverable, or a document that only discusses slides in passing.
- Prefer regenerating a deck from a structured spec over hand-editing packed XML. Use XML editing only when a supplied template must be preserved byte-for-byte.
- Never invent numeric claims or citations. If the user has not supplied data, ask or use clearly labeled placeholders.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 standard library only | `create_deck.py` from a JSON spec, `inspect_pptx.py`, and `validate_pptx.py` structure, fit, and contrast checks |
| 2. Enhanced | A host renderer or office suite can rasterize slides | Visual QA of every rendered slide and template thumbnails for layout mapping |
| 3. Fallback | No renderer is available | Deliver after structural and content checks only and state that visual QA was not performed |

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── references/
│   ├── deck-spec.md
│   └── design-rules.md
└── scripts/
    ├── create_deck.py
    ├── inspect_pptx.py
    └── validate_pptx.py
```

Paths below are relative to `<skill_dir>`. All scripts use only the Python standard library.

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/deck-spec.md`](references/deck-spec.md) | Step 3, writing the deck spec | Top-level and slide fields, layouts, theme, notes, and validation contract |
| [`references/design-rules.md`](references/design-rules.md) | Before choosing a palette, type scale, or layout | Story, palette, type, spacing, charts, and quality floor |

## Configuration

Copy `config.example.json` to `config.json` if you need different slide geometry or QA thresholds. The scripts work without it.

```json
{
  "slide_width_emu": 12192000,
  "slide_height_emu": 6858000,
  "safe_fonts": ["Arial", "Calibri", "Cambria", "Times New Roman", "Courier New"],
  "min_body_pt": 14,
  "min_caption_pt": 10,
  "min_contrast_ratio": 4.5,
  "default_theme": "themes/ocean-depths.json"
}
```

External renderers are optional. If a host tool can convert a deck to images, use it for visual QA. If not, say that visual QA was limited to structural and content checks; do not claim a render was inspected.

## Workflow

1. **Fix the brief.** Confirm the decision the deck should support, the audience, the live or read-alone context, and the slide count. A live talk gets roughly 1.5–2 minutes per slide plus questions; a pre-read must carry the whole narrative.
2. **Outline the story.** Use one message per slide. A common shape is: lead message → executive preview → sections → conclusion with next steps. Match the structure to the goal rather than forcing a template.
3. **Write the spec.** Create a UTF-8 JSON file following [`references/deck-spec.md`](references/deck-spec.md). Put real content in the spec, not placeholder text. Choose a theme and name it.
4. **Generate.** Run `python scripts/create_deck.py --spec <spec.json> --output <deck.pptx>`. Use `--config <config.json>` only for overrides.
5. **Inspect.** Run `python scripts/inspect_pptx.py <deck.pptx>`. Check slide order, text, and notes against the spec.
6. **Validate.** Run `python scripts/validate_pptx.py <deck.pptx>`. Fix errors in the spec and regenerate; never patch a generated file by hand.
7. **Visual QA.** Render every slide to images if a renderer is available. Inspect at full size for overflow, collisions, alignment, contrast, and leftover placeholders. Regenerate after every fix.
8. **Deliver.** Give the absolute path, slide count, slide ratio, and one sentence on what was verified.

## Design rules

Read [`references/design-rules.md`](references/design-rules.md) before choosing a palette, type scale, or layout. The short version:

- Pick a topic-specific palette. One color should dominate; use one sharp accent. Do not default to generic blue or cream.
- Use safe fonts when text fit matters. Fonts written into a `.pptx` are rendered by the viewer, not by this environment.
- Title 36–44 pt, section header 20–24 pt, body 14–16 pt, caption 10–12 pt. Keep at least 0.5 inch margins and 0.3 inch gaps.
- Every slide needs a visual element: a chart, icon, image, shape, or large stat. Never ship plain title plus bullets.
- Use whitespace or a background tint for separation. Do not use accent lines under titles, full-width color bars, or one-edge stripes; they read as generated filler.
- Vary layouts across a deck, but keep title positions, chart labels, and spacing identical for slides of the same type.

## Editing supplied templates

- Inspect first: `python scripts/inspect_pptx.py template.pptx` and render thumbnails if possible. Map each content section to a different template layout.
- Do all structural work (add, delete, reorder) before replacing text. A duplicated slide keeps references to the source slide's charts and embedded objects.
- Unpack with `zipfile`, not a shell unzip that rewrites paths. Edit slide XML with a namespace-preserving parser or a targeted text replacement; do not round-trip the whole package through a serializer that rewrites every prefix.
- Delete orphaned slides, media, and relationships after removals. Remove a slide's `<p:timing>` element when deleting animated shapes.
- Re-run `validate_pptx.py --original template.pptx` so template-inherited schema quirks are not reported as new regressions.
- If a local office suite is available, use it only for conversion or rendering. Do not depend on it to create the file.

## Scripts

```bash
python scripts/create_deck.py --spec deck.json --output deck.pptx
python scripts/create_deck.py --spec deck.json --output deck.pptx --config config.json
python scripts/inspect_pptx.py deck.pptx
python scripts/validate_pptx.py deck.pptx
python scripts/validate_pptx.py deck.pptx --original template.pptx
```

`create_deck.py` writes a complete package with theme, layouts, slides, notes, and core properties. `inspect_pptx.py` prints slide text and notes as markdown. `validate_pptx.py` checks ZIP integrity, XML well-formedness, relationships, content types, slide count, text fit heuristics, and text/background contrast.

## Failure modes

| Symptom | Fix |
| --- | --- |
| `spec error: ...` | Correct the JSON against `references/deck-spec.md`; do not hand-edit the generated `.pptx`. |
| `missing relationship target` | Regenerate the deck; if using a template, restore the referenced part or remove the dangling relationship. |
| `low contrast` warnings | Change the theme colors, not individual runs, and regenerate. |
| Text looks fine in code but overflows in render | Reduce words, enlarge the container, or split the slide. Never shrink body text below the configured floor. |
| A supplied font substitutes in the renderer | Leave extra width slack and do not trust that preview for fit; prefer a safe font for body text. |
| Visual QA unavailable | State that only structural and content checks were run. Do not claim the slides were visually inspected. |
