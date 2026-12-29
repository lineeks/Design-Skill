---
name: lineeks-frontend-design
description: Guide distinctive, intentional UI and web visual design: aesthetic direction, typography, layout, copy, and anti-template self-critique. Use when building or reshaping a web page, landing page, dashboard, or product interface; do not use for image generation or slide decks.
license: Apache-2.0
---

# lineeks-frontend-design

Act as the design lead on a brief that has already rejected generic work. Make deliberate choices about palette, typography, layout, and copy that are specific to the subject and audience. This skill guides visual decisions; it does not generate images or presentation files.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Any text-capable agent; no scripts or tools required | Brief extraction, design plan, build guidance, interface copy, and static self-critique |
| 2. Enhanced | The host can render or screenshot the page, or a theme skill is available | Inspect the rendered result at desktop and mobile widths and reuse validated theme tokens |
| 3. Fallback | No renderer is available | Review code-level accessibility and responsiveness and state that no rendered page was inspected |

## Scope

- Use for websites, landing pages, dashboards, and product interfaces that need a distinctive visual direction.
- Do not use for image generation, slide decks, or print artwork.

## Ground the work in the subject

If the brief does not name the product, audience, and primary job, infer one concrete proposal and confirm it before designing. Industry, materials, vocabulary, and real content are the source of distinctive choices. A children's toy site and an analyst dashboard should not share a visual language.

Build with the brief's real content throughout. If content is missing, write plausible copy that carries the same intentionality as the layout.

## Process

1. **Extract the brief.** Record subject, audience, primary action, constraints, and any explicit visual direction. Explicit direction always wins.
2. **Draft a compact design plan.** Write four sections:
   - Color: 4–6 named hex values with roles. One dominant tone, supporting tones, one sharp accent.
   - Type: one or two families with clearly distinct roles, plus a deliberate type scale.
   - Layout: one-sentence concept and a small ASCII wireframe. State alignment and rhythm.
   - Principles: two or three rules that make this page belong to this subject.
3. **Review the plan against the brief.** Ask whether the same plan would fit an unrelated product. If yes, revise that axis and say what changed and why.
4. **Build.** Implement the revised plan. Keep CSS specificity flat; section-level and element-level selectors often cancel each other's padding and margin.
5. **Critique.** Inspect the rendered result if the environment supports it. Remove one accessory: cut decoration that does not serve the brief. Verify responsive behavior, visible keyboard focus, reduced-motion support, and readable contrast.
6. **Deliver.** State the visual direction in two sentences and list the files or preview path. Reply in the user's language.

## Design principles

- The hero is the first thing people see. Open with the most characteristic element of the subject: a headline, image, live demo, interaction, or animation. A big number with a small label and a gradient accent is a default, not a decision.
- Typography carries personality. Use one family or two clearly different families. Follow a clear scale with intentional weights and spacing. Keep lines under about 80 characters; serif body text can run slightly longer with more line height.
- Structural devices encode information. Use borders, numbering, dividers, and labels only when they clarify relationships. Numbered markers are for real sequences.
- Motion answers user actions or directs attention once. A single orchestrated entrance is better than scattered fades and hovers on every card. Respect reduced-motion preferences.
- Spend boldness in one place. Keep everything around the memorable element quiet and disciplined.

## Anti-default checklist

These are legitimate choices for some briefs, but they are common generated defaults. Avoid them unless the brief asks for them:

- Warm cream background, high-contrast serif display, and terracotta accent.
- Near-black background with one acid-green or vermilion accent.
- Broadsheet layout with hairline rules and dense columns.
- Identical rounded cards with soft grey shadows and gradient washes.
- Tracked-out all-caps eyebrows above every heading.
- Meta strings joined with middle dots or labels built with spaced em dashes.
- Tinted near-black used as a black substitute, monospace micro-labels, and arrows appended to every link.
- One word in a headline highlighted in another color or italic.
- Numbered 01/02/03 markers when the content is not a sequence.

If the brief explicitly requests one of these looks, follow it exactly. Otherwise, spend the free axes elsewhere.

## Writing in the interface

- Words help people understand and use the product. Name things by what users understand, not by system structure.
- Use active voice and sentence case. A CTA says what happens: "Save changes", not "Submit".
- Keep action names consistent through a flow: "Publish" leads to "Published".
- Errors explain what happened and how to fix it. They do not apologize or blame the user.
- Empty states invite a next action. Notifications and labels do exactly one job each.
- Match tone to the brand and audience, but stay plain and legible to new users.

## Failure modes

| Symptom | Fix |
| --- | --- |
| The design could belong to any product | Return to the subject's vocabulary, materials, and real content; revise the plan before writing more code. |
| Every section is equally loud | Pick one memorable element and quiet everything else. |
| Cards all look identical | Revisit hierarchy; use layout, scale, and alignment before adding decoration. |
| Text feels like marketing filler | Replace it with plain, specific language from the user's perspective. |
| Focus rings or motion are missing | Add visible keyboard focus and respect reduced-motion preferences. |
| Rendered layout differs from the plan | Inspect the render, fix specificity and spacing conflicts, then recheck at mobile width. |
