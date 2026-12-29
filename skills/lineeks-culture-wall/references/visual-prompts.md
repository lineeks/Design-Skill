# Visual prompts for wall design

Reference for writing image prompts and directing revisions for culture-wall concepts. Use with `lineeks-gpt-image-2`; keep every prompt in a UTF-8 text file and log versions.

## Base prompt skeleton

Write each panel prompt in this order:

1. **Subject and type** — what the wall or panel communicates, for example "a wall-mounted culture panel about a reading corner".
2. **Format and ratio** — wall panel or elevation view; keep the original photo ratio for site-based visuals (often 16:9 landscape); flat front elevation for production intent.
3. **Style and medium** — pick one: hand-painted watercolor and gouache illustration, flat vector panel, soft pastel school mural, clean exhibition graphic. Do not stack conflicting style names.
4. **Layout and zones** — where the title, illustration, slogan, and quiet space sit; where a door or column must stay.
5. **Palette** — three to five role-named colors tied to the theme; keep a dominant tone and one accent.
6. **Exact text** — quote every visible string, state language, placement, weight, and reading distance.
7. **Constraints** — what must not change or appear: no people, no watermark, no extra doors or windows, no perspective distortion, no altered structure.

Example:

```text
A flat front elevation graphic for a school culture wall panel about labor education in a planting garden.
Wide landscape format matching the reference photo ratio. Warm hand-painted watercolor style with crisp edges.
Left third: illustration of children tending seedlings in raised beds; right two thirds: open cream paper area with the title
“劳动创造美好” in bold rounded Chinese lettering and one small subtitle line below. Palette: leaf green, warm cream,
earth brown, sky blue accent. Keep the wall outline, panel divisions, and existing columns exactly as reference.
No people photos, no extra text, no watermark, no perspective distortion.
```

## Local revision rules

- Open every revision with the lock sentence: "Preserve 100% of the original wall structure, dimensions, layout, columns, panel divisions, palette, and surrounding buildings. Do NOT add, remove, or resize any structural element."
- Name the change area precisely: "Change only area 2: replace the slogan text with ...". One area or change class per pass.
- Keep the same aspect ratio as the reference image; never crop or stretch to force a ratio.
- When adding elements such as columns, keep them within the architectural envelope (for example, column tops stay below the eaves coping).
- Do not combine a global style refresh with a local correction in the same request.
- If the reference photo is unclear, ask for a clearer photo instead of letting the model invent structure.

## Common snippets

| Goal | Prompt wording |
| --- | --- |
| Remove clutter | "Remove all people, vehicles, wires, bins, and temporary signs; keep only the architecture and the designed wall." |
| Clean up flaws | "Clean surface stains, cracks, and glare from the photo; keep materials and colors natural." |
| Extend the wall | "Extend the wall and ground naturally to the frame edges without changing panel rhythm or lettering scale." |
| Add a theme section | "On the reserved blank panel only, add a flat illustration of ... matching the existing line weight and palette." |
| Preserve an accent column | "Keep the yellow columns exactly as in the reference; do not recolor or remove them." |
| Flat vector for production | "Strict front elevation, no perspective, no shadows, solid flat colors, clean vector shapes, white background." |

## Image QA before showing the client

- Read every Chinese and English string character by character; regenerate on errors rather than editing text afterwards.
- Compare wall outline, panel count, door and window positions, columns, and roof line against the reference.
- Check that proportions still match the site photo; reject images that compress or widen the wall.
- Check text contrast against its background and that far-view slogans remain legible at thumbnail size.
- Record prompt file, reference image, and output file names together so approved versions can be traced.
