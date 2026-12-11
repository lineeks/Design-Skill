# Canvas spec format

The spec is a UTF-8 JSON object consumed by `scripts/create_canvas.py`. One spec produces one SVG.

## Top level

```json
{
  "title": "Quiet Signal",
  "labels": ["STUDY 01", "FIELD NOTES"],
  "motif": "field",
  "seed": 7,
  "size": {"width": 1200, "height": 1600},
  "margin": 120,
  "palette": {
    "bg": "F4F1EA",
    "ink": "17242E",
    "accent": "B85042",
    "soft": "D6D9D3"
  },
  "density": 28,
  "focus": "center"
}
```

## Fields

| Field | Type | Notes |
| --- | --- | --- |
| `title` | string | One short typographic gesture. Keep under 24 characters. |
| `labels` | array | Zero to two short uppercase labels. |
| `motif` | string | `field`, `grid`, `orbit`, or `stack`. |
| `seed` | integer | Same seed and spec reproduce the same artwork. |
| `size` | object | `width` and `height` in pixels, 300–4000. |
| `margin` | number | Safe margin in pixels; at least 5% of the shorter side. |
| `palette` | object | Six-digit hex colors: `bg`, `ink`, `accent`, `soft`. |
| `density` | integer | 8–80. Number of repeated marks or cells. |
| `focus` | string | `center`, `upper`, or `lower`. Controls visual weight. |

## Motifs

- `field`: accumulating marks across a calibrated field; good for quiet, systematic work.
- `grid`: a strict matrix with a few deliberate interruptions; good for analytical pieces.
- `orbit`: concentric and radial geometry; good for cosmic, acoustic, or cyclical ideas.
- `stack`: layered horizontal bands with suspended forms; good for geological or structural themes.

## Constraints

- The generator does not embed fonts. SVG text uses generic `serif` or `sans-serif` families declared in the file.
- Text is escaped before writing. No external assets or network references are emitted.
- Colors are validated as six-digit hex. Alpha is not supported in the spec.
- The generator does not claim print readiness. Use a configured converter and inspect the render.
