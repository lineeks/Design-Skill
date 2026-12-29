# Lineeks Design Skill

Agent Skills for designers. Copy, install, use — no build step.

English | [简体中文](README.md)

`7 skills` · `Python standard library scripts` · `Copy-to-install` · `Apache-2.0`

![Pick a skill by task](docs/assets/readme-skill-map-en.svg)

## Pick a skill by task

| Skill | Use it when | Main output | Details |
| --- | --- | --- | --- |
| <a id="lineeks-gpt-image-2"></a>[`lineeks-gpt-image-2`](#lineeks-gpt-image-2) | GPT-image-2 or OpenAI's official image API (including reference-image edits) | One PNG with path, size, and ratio | [Details](docs/skills/lineeks-gpt-image-2.md) |
| <a id="lineeks-pptx"></a>[`lineeks-pptx`](#lineeks-pptx) | Decks, pitches, `.pptx` / `.potx` | Structured PPT, notes, validation | [Details](docs/skills/lineeks-pptx.md) |
| <a id="lineeks-frontend-design"></a>[`lineeks-frontend-design`](#lineeks-frontend-design) | Websites, landing pages, dashboards, product UI | Visual plan, theme, type rules | [Details](docs/skills/lineeks-frontend-design.md) |
| <a id="lineeks-theme-factory"></a>[`lineeks-theme-factory`](#lineeks-theme-factory) | Palettes, fonts, themes, design tokens | Theme JSON, preview, CSS / JSON tokens | [Details](docs/skills/lineeks-theme-factory.md) |
| <a id="lineeks-pdf"></a>[`lineeks-pdf`](#lineeks-pdf) | PDF checks, creation, proofs, OCR, forms | PDF report, simple PDF, QA checklist | [Details](docs/skills/lineeks-pdf.md) |
| <a id="lineeks-canvas-design"></a>[`lineeks-canvas-design`](#lineeks-canvas-design) | Posters, covers, campaign visuals | Visual philosophy, SVG, optional PNG/PDF | [Details](docs/skills/lineeks-canvas-design.md) |
| <a id="lineeks-culture-wall"></a>[`lineeks-culture-wall`](#lineeks-culture-wall) | Campus/community culture walls, bulletin boards, wayfinding, piloti floors | Theme and content structure, layout, materials, audit and quote | [Details](docs/skills/lineeks-culture-wall.md) |

## How a request flows

![How a request flows through a skill](docs/assets/readme-workflow-en.svg)

- `description` is the only trigger; the agent uses it to decide whether to load the skill.
- `SKILL.md` is a short index: Scope → Capability tiers → References → Workflow, under 200 lines.
- Every skill declares Core / Enhanced / Fallback tiers; when a tool or key fact is missing, it names the blocker instead of pretending a step ran.

## Skill summaries

### lineeks-gpt-image-2

Calls GPT-image-2 series models through OpenAI's official Images API, one PNG per request; pass `--image` to switch to `images/edits` for reference-image edits and `--mask` for inpainting. Keys come only from a local `config.json` or `OPENAI_API_KEY`. Use it when the model or official API is named.

### lineeks-pptx

Generates structured PowerPoint decks from a JSON spec with title, content, comparison, timeline, section, and statement layouts, plus speaker notes. Can inspect text and notes and validate package structure, contrast, and minimum font sizes.

### lineeks-frontend-design

A visual decision framework for web and product interfaces: subject, palette, typography, layout, copy, and anti-template critique. Use it for landing pages, dashboards, product UI, and redesigns.

### lineeks-theme-factory

Ships ten themes with contrast validation, an HTML preview, and CSS / JSON design-token export. Use it to keep palettes and typography consistent across decks, pages, documents, and artwork.

### lineeks-pdf

Inspects PDF structure, metadata, fonts, and form fields, and creates simple vector PDFs. Advanced operations have explicit workflows and report blockers instead of pretending tools were used.

### lineeks-canvas-design

Writes a visual philosophy first, then uses a deterministic generator to create SVG posters, covers, and static art. Supports four motifs; PNG/PDF needs a host converter.

### lineeks-culture-wall

Plans campus or community culture walls from brief to buildable specification: theme and content matrix, layout and visual direction, material and process notes, audit checkpoints, and quotation structure. Pair it with `lineeks-gpt-image-2` for renderings, `lineeks-canvas-design` for vector panels, and `lineeks-theme-factory` for theme tokens.

## Install

Send the matching minimal prompt to your agent.

```text
Install lineeks-gpt-image-2
```

```text
Install lineeks-pptx
```

```text
Install lineeks-frontend-design
```

```text
Install lineeks-theme-factory
```

```text
Install lineeks-pdf
```

```text
Install lineeks-canvas-design
```

```text
Install lineeks-culture-wall
```

```text
Install all Lineeks design skills
```

The agent can resolve the repository URL itself; the install index is [`agent-install.md`](agent-install.md).

## Anatomy of a skill folder

![Anatomy of a skill folder](docs/assets/readme-anatomy-en.svg)

See [CONTRIBUTING.md](CONTRIBUTING.md) for layout rules, validation commands, and how to add a skill; naming rules live in [docs/naming.md](docs/naming.md).

## Docs

- [Installation](docs/install.md)
- [Agent install index](agent-install.md)
- [Platform directories](docs/platforms.md)
- [Naming rules](docs/naming.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Development

```powershell
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

## License

[Apache-2.0](LICENSE).