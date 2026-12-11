# Presentation design rules

These rules are deliberately conservative: they produce decks that open cleanly, read well in a meeting, and remain editable. Break them only when the brief explicitly asks for a different treatment.

## Story first

- One message per slide. If a slide needs two titles, split it.
- State the decision or takeaway in the title, not a topic label. Prefer "Cut onboarding time by 30%" to "Onboarding".
- A live deck needs about 1.5–2 minutes per slide and time for questions. A pre-read carries the whole narrative itself.
- Use a common pyramid: lead message → executive preview → sections → conclusion with next steps. Short decks may omit dividers; analytical reports lean on charts and tables.
- Never invent numbers, quotes, or sources. Mark placeholders clearly and remove them before delivery.

## Palette

- Choose a palette tied to the subject. If the palette would work for any unrelated topic, it is not specific enough.
- Let one color dominate roughly 60–70% of the visual weight. Add one or two supporting tones and one sharp accent.
- Use dark slides for the opening and closing, light slides for content, or commit to dark throughout. Keep the pattern consistent.
- Avoid generic defaults: pure blue because it looks corporate, cream because it looks warm, and equal-weight rainbow palettes.
- Check text contrast against the actual background. Body text needs at least 4.5:1; large titles need at least 3:1.

## Type

| Element | Size |
| --- | --- |
| Slide title | 36–44 pt, bold |
| Section header | 20–24 pt, bold |
| Body text | 14–16 pt |
| Caption | 10–12 pt, muted |

- Safe fonts render with predictable width in common viewers: Arial, Calibri, Cambria, Times New Roman, Courier New, Bookman Old Style, Century Schoolbook.
- Pair a safe serif for headings with a safe sans for body text if the deck needs personality.
- Fonts written into a `.pptx` render on the viewer's machine. A local QA preview may substitute a font; leave about 10% slack for fonts outside the safe list and do not trust that preview for exact fit.
- Never default to Aptos. It is missing from older installs and has unreliable metrics in many renderers.
- Align text left for paragraphs and lists. Center only titles and short statements.
- Do not end slide titles with a period.

## Layout and spacing

- Keep at least 0.5 inch from slide edges and 0.3 inch between content blocks.
- Every slide needs a visual element: a chart, icon, image, shape, or large stat. Never ship plain title plus bullets.
- Pick one motif and repeat it: a rounded image frame, a circle behind an icon, or a consistent card shape. Do not use a color bar or accent stripe as the motif.
- Vary layouts across a deck: two-column, icon rows, grids, half-bleed images, comparison columns, timelines. Keep title positions and spacing identical for slides of the same type.
- Fill a card with a subtle background tint or a restrained shadow. Do not add a one-edge border or an underline under every title.
- Leave breathing room. Do not fill every inch of the canvas.

## Charts and data

- Keep charts native and editable whenever the platform supports them. Use a rendered image only for chart types that have no native form.
- Give charts a title, data labels, palette colors from the theme, quiet gridlines, and consistent label styling across the deck.
- For stacked bars or columns, use center, inside-end, or inside-base labels. Outside-end labels can corrupt some files.
- Big numbers work best as 60–72 pt callouts with a short label underneath. Do not break a number and its unit across lines.

## Quality floor

Before delivery, check:

- No text is cut off, overflowing, or wrapped mid-word.
- No elements overlap or sit closer than 0.3 inch.
- Margins are at least 0.5 inch.
- Columns, cards, and titles align across slides of the same type.
- Icons and text have strong contrast against their background.
- No template placeholder text remains.
- Every visual element is inside the slide boundary.
- The deck has been regenerated after every fix.

If no renderer is available, say that visual QA was limited to structural and content checks. Do not claim a render was inspected.
