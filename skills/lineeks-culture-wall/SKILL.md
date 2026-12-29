---
name: lineeks-culture-wall
description: Plan campus culture walls, exhibition walls, display boards, sign systems, and outdoor feature walls from brief to production-ready specification: theme and content structure, layout, visual direction, material and process notes, audit checks, and quotation structure. Use for culture walls, campus culture displays, bulletin boards, planting-garden signs, wayfinding, corridor or piloti-floor theme walls; do not use for pure image prompts or single flat artworks (use lineeks-gpt-image-2 or lineeks-canvas-design) or for slide decks (use lineeks-pptx).
license: Apache-2.0
---

# lineeks-culture-wall

Turn a campus or community brief into a buildable culture-wall specification. This skill owns the design logic, content structure, material and audit notes, and quotation skeleton. It calls other skills for images, vector artwork, themes, and PDF proofs, and it never invents site measurements or code clauses.

## Scope

- Use for culture walls, theme walls, exhibition walls, display boards, bulletin boards, planting-garden signs, wayfinding, and corridor, stairwell, piloti-floor, or boundary-wall refreshes.
- Do not use for pure image-model prompts (use `lineeks-gpt-image-2`), deterministic SVG art (use `lineeks-canvas-design`), or slide decks (use `lineeks-pptx`).
- Treat dimensions, exposure, structural loads, budgets, and approval rules as project facts. Ask for missing facts; mark assumptions clearly in the deliverable.
- Keep all copy, symbols, and imagery appropriate to the audience and free of real student personal data.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Any text-capable agent; no scripts required | Brief decomposition, theme and content matrix, layout grid, material shortlist, audit checklist, and quotation skeleton |
| 2. Enhanced | Image, vector, theme, or PDF tools are available | Direction boards and wall renderings via `lineeks-gpt-image-2`, panel artwork via `lineeks-canvas-design`, tokens via `lineeks-theme-factory`, proofs via `lineeks-pdf` |
| 3. Fallback | No image tool, or key project facts are missing | Deliver the structured brief, checklist, and an explicit list of open questions; state what was not rendered or measured |

Never claim a wall was rendered, measured, or audited on site when only a text plan was produced.

## Layout

```
<skill_dir>/
├── SKILL.md
└── references/
    ├── themes-and-formats.md
    ├── materials-and-production.md
    ├── visual-prompts.md
    └── audit-and-quotation.md
```

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/themes-and-formats.md`](references/themes-and-formats.md) | Steps 1–3, choosing theme, wall type, and content | Wall typologies, theme library, content matrix, and copy rules by viewing distance |
| [`references/materials-and-production.md`](references/materials-and-production.md) | Step 5, writing production notes | Foundations, frames, substrates, finishes, lettering, lighting, simplification rules |
| [`references/visual-prompts.md`](references/visual-prompts.md) | Step 4, asking for renderings or local revisions | Base prompt skeleton, local-edit lock rules, and image QA checks |
| [`references/audit-and-quotation.md`](references/audit-and-quotation.md) | Steps 6–7, audit and pricing | Audit checkpoints, common deductions, quotation table, and inclusion rules |

## Workflow

1. **Fix the project facts.** Record wall type, run length and height, indoor or outdoor exposure, main viewing distance, audience, budget band, structural limits (base, eaves, load-bearing members), and approval steps. Missing measurements block production specs; list them instead of guessing.
2. **Choose theme and storyline.** Pick one main theme and two to four sections. Write one message per panel, sequence panels by walking path or left to right, and keep each panel's copy within its viewing distance. Follow [`references/themes-and-formats.md`](references/themes-and-formats.md).
3. **Design the layout.** Fix the grid, reading band, and zones (title, body, illustration, slogan). Use a limited palette with role names; keep one dominant tone and one accent. Reserve quiet space so dense copy never sits behind decoration.
4. **Set the visual direction.** When image tools are available, write a prompt file per panel following [`references/visual-prompts.md`](references/visual-prompts.md) and generate with `lineeks-gpt-image-2`. On revisions, keep structure, proportions, and palette locked and change one named area per pass. Without image tools, deliver the art brief and layout diagram.
5. **Write production notes.** For every component name the substrate, frame, finish, and process from [`references/materials-and-production.md`](references/materials-and-production.md). Simplify detail to what cutting, welding, moulding, or UV printing can actually produce. Flag structural and electrical items for qualified review.
6. **Audit and quote.** Run the audit checkpoints; then build the quotation by component and unit with management fee and tax already inside the unit price, using [`references/audit-and-quotation.md`](references/audit-and-quotation.md). Keep cells terse and list exclusions.
7. **Deliver.** Provide the panel list, copy proof, layout and material schedule, quotation, and open questions. State which checks were completed and which are assumptions.

## Design rules

- One wall, one story: a dominant theme and no more than four supporting sections.
- Reading band 1.2–1.6 m above finished floor for standing viewers; keep body copy above 24 mm cap height at 1–2 m and slogans far larger. Confirm the actual distance before sizing type.
- Outdoor walls use weather-resistant finishes with a topcoat; indoor boards use fire-retardant substrates where required.
- Detail must survive manufacture: avoid hairline gaps, tiny floating islands, deep undercuts, and unbroken curves that cannot be cut or welded.
- Never alter wall structure, proportions, or the approved palette during a local revision. Local means local.

## Working with other skills

- `lineeks-gpt-image-2`: text-to-image and `--image` edits for direction boards and wall renderings.
- `lineeks-canvas-design`: SVG panel artwork, outdoor plaques, and plan diagrams.
- `lineeks-theme-factory`: palette and typography tokens reused across panels, boards, and documents.
- `lineeks-pdf`: proof packages, print-ready summaries, and review PDFs.

## Failure modes

| Symptom | Fix |
| --- | --- |
| No site dimensions or photos | Ask for measurements and elevation photos; deliver concept structure only and list what blocks production specs |
| Copy too long for the wall | Cut to one message per panel; move detail to an adjacent explanation board or leave it out |
| Rendering changed the wall or layout | Re-run with the lock sentence from `references/visual-prompts.md`; change one named area per pass |
| Material looks good but cannot be made | Simplify curves, increase minimum feature size, split into cut layers, and confirm with the fabricator |
| Quote has separate management fee or tax columns | Fold both into the unit price; keep one amount column and short remarks |
| Structural or power work appears | Flag it for a qualified engineer or electrician; never size anchors or wiring from a template |
