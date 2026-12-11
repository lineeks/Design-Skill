# Theme schema

A theme is a UTF-8 JSON object with exactly the roles used by the design skills. Keep names lowercase ASCII with hyphens for the file, and a human-readable display `name` inside the file.

## Required structure

```json
{
  "name": "Ocean Depths",
  "description": "Calm maritime palette with deep teal accents for professional and trust-building work.",
  "colors": {
    "bg": "F7FAFC",
    "surface": "E8F0F4",
    "text": "102A43",
    "muted": "486581",
    "accent": "1F5E70",
    "accent2": "0E6B63",
    "inverse": "FFFFFF"
  },
  "fonts": {
    "heading": "Cambria",
    "body": "Calibri"
  }
}
```

## Color roles

| Role | Meaning |
| --- | --- |
| `bg` | Main page or slide background |
| `surface` | Card, panel, or alternating section background |
| `text` | Primary body and heading text |
| `muted` | Captions, metadata, and secondary text |
| `accent` | Primary action and dominant brand color |
| `accent2` | Secondary highlight and supporting emphasis |
| `inverse` | Text or controls on top of `accent` / `accent2` |

Use six-digit hex without `#`. Alpha belongs in a separate role; do not encode it in the hex string.

## Font roles

- `heading`: display, titles, and section headers.
- `body`: paragraphs, labels, tables, and captions.

Use one or two families with clearly distinct roles. Prefer widely available fonts when text fit or offline rendering matters.

## Contrast contract

`theme_cli.py validate` checks:

- `text` and `muted` against both `bg` and `surface` at `min_text_contrast` (default 4.5:1).
- `accent` and `accent2` against both backgrounds at `min_large_text_contrast` (default 3:1) because they are primarily used for large or graphic elements.
- `inverse` against `accent` and `accent2` at `min_text_contrast`.

If a theme intentionally fails a pair, document it and change the role mapping in the receiving artifact. Do not lower the threshold to make validation pass.

## Export formats

- `css`: emits `:root` custom properties `--color-*`, `--font-heading`, and `--font-body`.
- `json`: emits a normalized token object with `#`-prefixed colors.

Generated previews and token files belong in ignored output directories, not in the skill directory.
