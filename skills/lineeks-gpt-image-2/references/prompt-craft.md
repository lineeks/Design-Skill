# Prompt craft for GPT-image-2

This reference describes how to write prompts that go into `scripts/generate_image.py`. For text-to-image the script sends one text prompt to the OpenAI Images API and returns one PNG. For reference-image edits, pass images with `--image` (and optionally `--mask`) and the same prompt patterns below apply: the preservation sections matter most on edit requests.

Compose every prompt in a UTF-8 text file, one image intent per file. Keep the prompt concrete and scannable: models weight concrete nouns, materials, and explicit exclusions more than adjectives.

## Six-block structure

Build long prompts in this order. Skip a block only when it has nothing to say.

| # | Block | What to state | Example wording |
| --- | --- | --- | --- |
| 1 | Subject | What the image is, who or what is in it, one-line scene | "A single hand-thrown celadon vase on a plaster plinth" |
| 2 | Composition | Framing, subject placement, camera distance, negative space | "Centered, eye-level, generous empty wall above the subject" |
| 3 | Light and mood | Source, direction, time of day, color temperature, atmosphere | "Soft morning light from the left, warm neutral mood" |
| 4 | Palette and materials | Three to five colors with roles, surface materials, texture | "Muted sage, off-white plaster, dark walnut base" |
| 5 | Text and typography | Exact strings, placement, size, type style, language; omit if no text | See "Text in images" below |
| 6 | Constraints | What must stay, what must not appear, output medium | "No people, no watermark; clean edges, realistic shadows" |

Block order matters less than clarity, but never leave block 6 implicit on a request where drift is expensive (brand posters, architecture, repeated series).

Example prompt assembled from the blocks:

```text
A wall-mounted exhibition panel illustrating a campus reading corner, watercolor and
gouache illustration with crisp hand-painted edges. Centered composition, wide 16:9
framing, clear margins for wall mounting. Soft daylight from the upper left, gentle
shadows under the illustrated shelf. Palette: warm cream paper, leaf green, ochre,
soft sky blue. Title text on the right panel reading “书香校园”, bold rounded Chinese
lettering, large and legible from across a courtyard. Keep the illustration flat and
tidy; no photographs, no extra text, no watermark, no people's faces in close-up.
```

## Category patterns

Start from the category's primary requirement, then add the blocks.

| Category | Specify first | Avoid |
| --- | --- | --- |
| Poster / key visual | One focal idea, poster orientation, where the headline sits | Piling several scenes into one frame |
| Cover / editorial art | Medium (print, risograph, gouache), quiet area reserved for the title | Busy detail behind the title |
| Product shot | Product geometry, surface material, backdrop, reflection and shadow behavior | Unrequested props, brand logos you do not own |
| Architecture / interior | Fixed viewpoint, real materials, structural elements to preserve | Altered room count, doors, windows, or floor plan |
| Culture wall / exhibition graphic | Wall format, reading distance, illustration style, exact slogan text | Dense small copy, mismatched art styles across panels |
| Illustration / editorial scene | Style anchor (medium, brush, line quality), palette, one action | Stacking conflicting style names |
| Portrait / figure | Age band, pose, wardrobe, gaze, background separation | Ambiguous face details; keep one subject per prompt |
| Pattern / texture | Repeat logic, scale, edge behavior, color count | Vague "decorative background" without structure |

## Text in images

- Quote the exact string, including punctuation, and state the language: `Title text reading “书香校园”`.
- Keep strings short. A headline and at most one subtitle is a reliable scope; long paragraphs are not.
- State placement, size relative to the frame, and weight: "small caption in the lower-left corner", "large bold numeral in the center".
- Describe the lettering style in plain words ("rounded hand-painted lettering", "condensed grotesque capitals").
- Always proofread the generated image character by character. If text is garbled or altered, regenerate with a shorter string and a more explicit placement instead of delivering it.

## Preserve and refine

Reference images passed with `--image` are numbered in the order given; refer to them as "image 1", "image 2" in the prompt. Separate preservation from change:

1. Open with a lock sentence: "Preserve 100% of the original architecture, layout, furniture placement, materials, colors, textures, proportions, decorative elements, and camera angle. Do NOT add, remove, redesign, or replace any element."
2. List the allowed change as a numbered line, one group per request: "Change only: replace the slogan text with ...".
3. Keep one class of change per generation. Do not bundle a global style shift with a micro fix.
4. Restate the lock sentence on every iteration; edits drift when the constraint is implied.

For plans or reference drafts, add one more sentence: "If a line or label is unclear, ask before inventing a layout instead of completing it yourself."

## Realism polish template

Use this four-part template when a render looks synthetic and the structure must stay untouched. It is tuned for architectural and interior visuals but the structure generalizes.

```text
Transform this image into an ultra-photorealistic architectural photograph.
Preserve 100% of the original architecture, layout, furniture placement, materials,
colors, textures, proportions, decorative elements, and camera angle.
Do NOT add, remove, redesign, or replace any element.
Enhance realism only through: physically accurate global illumination, natural light
bounce, soft shadow gradients, ray-traced reflections, and real-world material response.
Apply subtle micro imperfections: fabric fiber detail, natural wood grain variation,
slight surface irregularities, minimal dust particles, and realistic glass reflections.
Professional architectural photography, balanced HDR exposure, natural color grading,
ultra-high resolution, 8K detail.
```

The four parts are: lock the original, add realism through physics only, add micro imperfections, then close with quality keywords. Micro imperfections are what separate "render" from "photo"; omit them and the result stays plasticky.

## Lighting phrase builder

Lighting gets more predictable when it is written as a clause instead of adjectives:

```text
[space and style], lit by [source] coming from [direction], [time or color temperature],
[hard or soft light], with [one specific shadow, bounce, or falloff].
Photographic, shot on a full-frame camera.
```

| Space | Lighting that reads naturally |
| --- | --- |
| Living room | Low side-window golden-hour light, long soft shadows on the floor |
| Bedroom | 2700K warm lamp light, amber bedside glow, dusk outside |
| Kitchen | 4000K neutral daylight, even light from a large window |
| Bathroom | Diffuse light through frosted glass, cool neutral, no hard shadows |
| Study | 5000K side daylight, soft shadow under the desk |
| Exterior facade | Low-angle warm light, long shadows, sky gradient, no lens flare |

## Negative and exclusion phrasing

Write what the model should not do as complete instructions, not as single words:

- "Do not include any text, watermark, logo, or signature." (only when no text is wanted)
- "Do not add, remove, or rearrange any object."
- "No people, no vehicles, no clutter in the background."
- "Do not make the style photorealistic; keep it flat and hand-drawn."

## Failure modes

| Symptom | Fix |
| --- | --- |
| Text is garbled or altered | Shorten to one exact quoted string, state language and placement, regenerate; proofread again |
| Extra or missing objects | Repeat the lock sentence and enumerate the elements to preserve |
| Style drifts generic | Name a concrete medium or process and one or two defining traits; remove conflicting style words |
| Composition ignores the layout | Move layout to block 2 and remove competing placement instructions |
| Ratio feels wrong | Confirm `--size` matches the orientation; extreme ratios are approximate and should be stated as such |
| Hands, faces, or fine geometry break down | Simplify the pose, widen the shot, or keep one subject per generation and retry |
