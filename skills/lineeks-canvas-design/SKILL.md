---
name: lineeks-canvas-design
description: Create original static visual art such as posters, covers, and campaign graphics from a written visual philosophy, with deterministic SVG generation and PNG/PDF conversion when available. Use for museum-quality single-page visual pieces; do not use for UI screens, slide decks, or image model requests.
license: Apache-2.0
---

# lineeks-canvas-design

Turn a subtle brief into a single-page visual artwork. Work in two passes: first write a short visual philosophy, then express it on a canvas with a deterministic generator. The goal is a considered art object, not a decorated document.

## Scope

- Use for posters, covers, campaign graphics, and abstract visual pieces where the main deliverable is a static image.
- Do not use for UI screens (use `lineeks-frontend-design`), slide decks (use `lineeks-pptx`), or requests for an image model (use the relevant image generation skill).
- Create original work. Do not copy an existing artist's composition, motif, or recognizable style.
- Text is a visual accent, not the message. Keep it sparse, essential, and integrated into the composition.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 standard library only | Write the philosophy and spec and generate a deterministic SVG with `create_canvas.py` |
| 2. Enhanced | A `converter` command is configured (for example `rsvg-convert`) | `--convert` renders the SVG to PNG or PDF and prints `preview_path` |
| 3. Fallback | No converter is configured | Deliver the SVG and state that PNG/PDF conversion was not performed; never claim a render exists |

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── references/
│   ├── philosophy-guide.md
│   └── canvas-spec.md
└── scripts/
    └── create_canvas.py
```

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/philosophy-guide.md`](references/philosophy-guide.md) | Step 1, writing the visual philosophy | Movement naming, paragraph structure, craft standard, and how to derive the spec |
| [`references/canvas-spec.md`](references/canvas-spec.md) | Step 3, writing the canvas spec | Spec fields, motifs, palette, typography limits, and constraints |

## Configuration

Copy `config.example.json` to `config.json` only if you need custom converters or output paths.

```json
{
  "default_size": [1200, 1600],
  "default_seed": 7,
  "converter": "",
  "min_text_contrast": 4.5,
  "preview_command": ""
}
```

`converter` may be a command template containing `{input}` and `{output}`, for example `rsvg-convert -o {output} {input}`. If no converter is configured, deliver the generated SVG and say that PNG/PDF conversion was not performed.

## Workflow

1. **Write the philosophy.** Create a `.md` file with a 1–2 word movement name and 4–6 concise paragraphs describing space, form, color, rhythm, composition, and hierarchy. Repeat the craft standard once or twice: the piece should look meticulous and expert, not casual. Do not describe the literal brief in the philosophy.
2. **Find the subtle reference.** Identify the niche conceptual thread beneath the request. It should be felt by people who know the subject and remain abstract to everyone else. Never explain the reference in large text.
3. **Write the canvas spec.** Follow [`references/canvas-spec.md`](references/canvas-spec.md). Choose one motif, a limited palette, and one deliberate typographic gesture. Keep text to a title and at most two labels.
4. **Generate.** Run `python scripts/create_canvas.py --spec <spec.json> --output <art.svg>`. The same seed and spec always produce the same composition.
5. **Convert if possible.** With a configured converter, render the SVG to PNG or PDF. If no renderer exists, state that limitation and deliver the SVG.
6. **Second pass.** Refine the existing composition rather than adding more graphics: tighten spacing, unify the palette, and remove one element. Regenerate from the spec. Never claim a museum-quality result without inspecting a render.
7. **Deliver.** Provide the absolute path(s), the philosophy file, canvas size, and one sentence on what was visually verified. Reply in the user's language.

## Visual principles

- Information lives in form, space, color, and repetition. Text anchors what the composition already shows.
- Use one motif: accumulated marks, concentric geometry, a strict grid, layered fields, or suspended shapes. Carry it across the whole canvas.
- Treat the subject like a specimen from an imaginary discipline: systematic reference markers, quiet labels, and patient repetition.
- One typographic gesture may be bold; everything else stays restrained. Keep all text inside the canvas with clear margins.
- Choose a limited palette tied to the philosophy. Avoid generic gradients, neon-on-black defaults, and decorative noise.
- Leave breathing room. Every element must have a deliberate relationship to the edges and to its neighbors.
- The final pass is subtraction. If an idea requires a new shape, ask how the existing shapes can become more coherent first.

## Scripts

```bash
python scripts/create_canvas.py --spec poster.json --output outputs/poster.svg
python scripts/create_canvas.py --spec poster.json --output outputs/poster.svg --config config.json
python scripts/create_canvas.py --spec poster.json --output outputs/poster.svg --convert
```

`create_canvas.py` supports the `field`, `grid`, `orbit`, and `stack` motifs with deterministic pseudo-random variation. It writes a self-contained SVG with no external assets. `--convert` calls the configured converter and prints `preview_path=<absolute path>` on success.

## Failure modes

| Symptom | Fix |
| --- | --- |
| The result reads as a document with decoration | Return to the philosophy; reduce text and strengthen the spatial system. |
| Too many ideas compete | Keep one motif and one typographic gesture; remove the rest. |
| Text overlaps or leaves the canvas | Increase margins or reduce the title length in the spec. |
| The same brief produces unrelated styles | Write the philosophy first and derive every color and shape from it. |
| No PNG/PDF is available | Deliver the SVG and state that conversion was not performed. |
| The composition feels random | Lower variation, increase repetition, and regenerate with the same seed. |
