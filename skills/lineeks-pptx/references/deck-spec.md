# Deck spec format

The deck spec is a UTF-8 JSON object consumed by `scripts/create_deck.py`. Keep it next to generated artifacts but outside the skill directory; `outputs/` and `prompts/` are ignored by Git.

## Top level

```json
{
  "title": "Q4 Product Review",
  "theme": {
    "name": "Custom Theme",
    "bg": "FFFFFF",
    "surface": "F2F6F7",
    "text": "17242E",
    "muted": "526675",
    "accent": "1F5E70",
    "accent2": "0E7C6B",
    "inverse": "FFFFFF",
    "heading_font": "Cambria",
    "body_font": "Calibri"
  },
  "slides": []
}
```

- `title` is required and becomes the file's core title.
- `theme` is optional. Omitted keys use the built-in theme. Colors are six-digit hex without `#`.
- `slides` is required and must be a non-empty array.

## Slide fields

Every slide accepts:

| Field | Type | Notes |
| --- | --- | --- |
| `layout` | string | `title`, `section`, `content`, `statement`, `comparison`, or `timeline`. Defaults to `content`. |
| `title` | string | Main slide message. Avoid a period at the end. |
| `subtitle` | string | Kicker for `title` and `content` layouts. |
| `note` | string | Speaker note. Keep it out of slide text. |

Layout-specific fields:

| Layout | Extra fields |
| --- | --- |
| `title` | `subtitle` |
| `section` | `number` |
| `statement` | `quote`, `attribution` |
| `content` | `bullets` (array of strings), `cards` (array of `{ "title", "text" }`, at most 3) |
| `comparison` | `columns` (exactly two `{ "title", "bullets" }` objects) |
| `timeline` | `steps` (2–5 `{ "label", "detail" }` objects) |

`content` slides may use either `bullets` or `cards`, not both. Prefer cards for parallel ideas and bullets for a short sequence of claims.

## Example

```json
{
  "title": "Design System Update",
  "theme": {
    "name": "Forest Canopy",
    "bg": "FFFFFF",
    "surface": "EEF3EA",
    "text": "1F2A24",
    "muted": "5B6B61",
    "accent": "2C5F2D",
    "accent2": "4E7C52",
    "inverse": "FFFFFF",
    "heading_font": "Cambria",
    "body_font": "Calibri"
  },
  "slides": [
    {
      "layout": "title",
      "title": "Design System Update",
      "subtitle": "Q4 review",
      "note": "Open with the decision this deck supports."
    },
    {
      "layout": "content",
      "title": "Three shifts",
      "subtitle": "Overview",
      "cards": [
        { "title": "Tokens", "text": "One source for color and type." },
        { "title": "Layouts", "text": "Fewer frames, clearer intent." },
        { "title": "QA", "text": "Check contrast and overflow." }
      ],
      "note": "Keep this to 60 seconds."
    },
    {
      "layout": "comparison",
      "title": "Before and after",
      "columns": [
        { "title": "Before", "bullets": ["Local styles", "Inconsistent spacing"] },
        { "title": "After", "bullets": ["Shared tokens", "Repeatable layouts"] }
      ]
    },
    {
      "layout": "timeline",
      "title": "Next steps",
      "steps": [
        { "label": "Audit", "detail": "Inventory current screens." },
        { "label": "Pilot", "detail": "Apply tokens to one flow." },
        { "label": "Rollout", "detail": "Migrate the remaining views." }
      ]
    }
  ]
}
```

## Validation contract

`create_deck.py` rejects unknown layouts, malformed colors, wrong field types, more than three cards, fewer than two timeline steps, and comparison slides without exactly two columns. It prints `WARNING` to stderr when the body font is not in `config.safe_fonts`; the deck is still created.

`validate_pptx.py` checks ZIP integrity, XML well-formedness, declared content types, relationship targets, placeholder text, minimum type sizes, and text/background contrast. Fix the spec and regenerate rather than patching the package.
