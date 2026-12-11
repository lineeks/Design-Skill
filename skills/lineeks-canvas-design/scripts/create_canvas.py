#!/usr/bin/env python3
"""Create deterministic SVG canvas art from a JSON spec using only stdlib."""

from __future__ import annotations

import argparse
import html
import json
import math
import random
import shlex
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
MOTIFS = {"field", "grid", "orbit", "stack"}
COLOR_KEYS = ("bg", "ink", "accent", "soft")
GENERIC_FONTS = {"serif", "sans-serif"}


def load_config(path: Path | None) -> dict[str, object]:
    source = path or SKILL_DIR / "config.json"
    if not source.is_file():
        source = SKILL_DIR / "config.example.json"
    config: dict[str, object] = {
        "default_size": [1200, 1600],
        "default_seed": 7,
        "converter": "",
        "min_text_contrast": 4.5,
        "preview_command": "",
    }
    if source.is_file():
        data = json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        config.update(data)
    return config


def normalize_hex(value: object, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a hex color string")
    color = value.strip().lstrip("#")
    if len(color) != 6 or any(ch not in "0123456789ABCDEFabcdef" for ch in color):
        raise ValueError(f"{field} must be six hex digits")
    return color.upper()


def validate_spec(spec: dict[str, object]) -> dict[str, object]:
    if not isinstance(spec, dict):
        raise ValueError("spec must be a JSON object")
    title = spec.get("title")
    if not isinstance(title, str) or not title.strip() or len(title) > 24:
        raise ValueError("title must be 1-24 characters")
    labels = spec.get("labels", [])
    if not isinstance(labels, list) or len(labels) > 2:
        raise ValueError("labels must be a list of at most two strings")
    if any(not isinstance(label, str) or len(label) > 24 for label in labels):
        raise ValueError("each label must be a string of at most 24 characters")
    motif = spec.get("motif", "field")
    if motif not in MOTIFS:
        raise ValueError(f"unknown motif: {motif!r}")
    size = spec.get("size") or {}
    if not isinstance(size, dict):
        raise ValueError("size must be an object")
    width, height = int(size.get("width", 1200)), int(size.get("height", 1600))
    if not 300 <= width <= 4000 or not 300 <= height <= 4000:
        raise ValueError("size width and height must be between 300 and 4000")
    margin = int(spec.get("margin", round(min(width, height) * 0.08)))
    if margin < min(width, height) * 0.05:
        raise ValueError("margin must be at least 5% of the shorter side")
    if margin > min(width, height) * 0.25:
        raise ValueError("margin must be at most 25% of the shorter side")
    palette = spec.get("palette")
    if not isinstance(palette, dict):
        raise ValueError("palette must be an object")
    colors = {key: normalize_hex(palette.get(key), f"palette.{key}") for key in COLOR_KEYS}
    density = int(spec.get("density", 28))
    if not 8 <= density <= 80:
        raise ValueError("density must be between 8 and 80")
    focus = spec.get("focus", "center")
    if focus not in {"center", "upper", "lower"}:
        raise ValueError("focus must be center, upper, or lower")
    seed = int(spec.get("seed", 7))
    return {
        "title": title.strip(),
        "labels": [label.strip() for label in labels],
        "motif": motif,
        "size": {"width": width, "height": height},
        "margin": margin,
        "palette": colors,
        "density": density,
        "focus": focus,
        "seed": seed,
    }


def field_marks(rng: random.Random, spec: dict[str, object]) -> list[str]:
    width, height = spec["size"]["width"], spec["size"]["height"]
    margin = spec["margin"]
    colors = spec["palette"]
    focus_y = {"center": 0.5, "upper": 0.33, "lower": 0.68}[spec["focus"]]
    marks: list[str] = []
    for index in range(spec["density"]):
        x = rng.uniform(margin, width - margin)
        y = height * focus_y + rng.gauss(0, height * 0.11)
        y = max(margin, min(height - margin, y))
        r = rng.uniform(2, 10)
        fill = colors["accent"] if index % 5 == 0 else colors["ink"]
        opacity = rng.uniform(0.35, 0.95)
        marks.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#{fill}" opacity="{opacity:.2f}"/>'
        )
    return marks


def grid_marks(rng: random.Random, spec: dict[str, object]) -> list[str]:
    width, height = spec["size"]["width"], spec["size"]["height"]
    margin = spec["margin"]
    colors = spec["palette"]
    columns = max(4, math.ceil(math.sqrt(spec["density"])))
    rows = max(4, math.ceil(spec["density"] / columns))
    cell_w = (width - 2 * margin) / columns
    cell_h = (height - 2 * margin) / rows
    marks: list[str] = []
    for row in range(rows):
        for col in range(columns):
            x = margin + col * cell_w
            y = margin + row * cell_h
            choice = rng.random()
            if choice < 0.14:
                fill = colors["accent"]
                size = min(cell_w, cell_h) * rng.uniform(0.38, 0.72)
                ox = (cell_w - size) / 2
                oy = (cell_h - size) / 2
                marks.append(
                    f'<rect x="{x + ox:.1f}" y="{y + oy:.1f}" width="{size:.1f}" '
                    f'height="{size:.1f}" fill="#{fill}"/>'
                )
            elif choice < 0.45:
                cx = x + cell_w / 2
                cy = y + cell_h / 2
                marks.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{min(cell_w, cell_h) * 0.08:.1f}" '
                    f'fill="#{colors["ink"]}" opacity="0.7"/>'
                )
    return marks


def orbit_marks(rng: random.Random, spec: dict[str, object]) -> list[str]:
    width, height = spec["size"]["width"], spec["size"]["height"]
    cx = width / 2
    cy = height * {"center": 0.5, "upper": 0.36, "lower": 0.64}[spec["focus"]]
    max_r = min(width, height) * 0.36
    colors = spec["palette"]
    marks: list[str] = []
    rings = max(5, spec["density"] // 3)
    for index in range(rings):
        r = max_r * (index + 1) / rings
        dash = rng.uniform(1, 6)
        marks.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
            f'stroke="#{colors["soft"]}" stroke-width="1.5" stroke-dasharray="{dash:.1f} {dash * 2:.1f}"/>'
        )
    for index in range(spec["density"]):
        angle = rng.uniform(0, math.tau)
        r = rng.uniform(max_r * 0.18, max_r)
        x = cx + math.cos(angle) * r
        y = cy + math.sin(angle) * r
        dot_r = rng.uniform(1.5, 5)
        fill = colors["accent"] if index % 4 == 0 else colors["ink"]
        marks.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot_r:.1f}" fill="#{fill}" opacity="0.85"/>'
        )
    return marks


def stack_marks(rng: random.Random, spec: dict[str, object]) -> list[str]:
    width, height = spec["size"]["width"], spec["size"]["height"]
    margin = spec["margin"]
    colors = spec["palette"]
    bands = max(5, spec["density"] // 3)
    top = height * {"center": 0.28, "upper": 0.16, "lower": 0.40}[spec["focus"]]
    bottom = height - margin
    step = (bottom - top) / bands
    marks: list[str] = []
    for index in range(bands):
        y = top + index * step
        inset = margin + rng.uniform(0, margin * 0.7)
        band_w = width - 2 * inset
        band_h = step * rng.uniform(0.25, 0.62)
        fill = colors["accent"] if index % 4 == 0 else colors["soft"]
        marks.append(
            f'<rect x="{inset:.1f}" y="{y:.1f}" width="{band_w:.1f}" '
            f'height="{band_h:.1f}" fill="#{fill}" opacity="0.9"/>'
        )
        if index % 3 == 1:
            x = inset + band_w * rng.uniform(0.2, 0.8)
            marks.append(
                f'<circle cx="{x:.1f}" cy="{y + band_h / 2:.1f}" r="{band_h * 0.55:.1f}" '
                f'fill="#{colors["ink"]}" opacity="0.82"/>'
            )
    return marks


def text_marks(spec: dict[str, object]) -> list[str]:
    width, height = spec["size"]["width"], spec["size"]["height"]
    margin = spec["margin"]
    colors = spec["palette"]
    title = html.escape(spec["title"])
    marks = [
        f'<text x="{margin}" y="{height - margin}" font-family="serif" '
        f'font-size="{min(width, height) * 0.055:.0f}" fill="#{colors["ink"]}">{title}</text>'
    ]
    for index, label in enumerate(spec["labels"]):
        y = margin + index * 26
        marks.append(
            f'<text x="{width - margin}" y="{y}" text-anchor="end" font-family="sans-serif" '
            f'font-size="{min(width, height) * 0.018:.0f}" letter-spacing="2" '
            f'fill="#{colors["accent"]}">{html.escape(label)}</text>'
        )
    return marks


def build_svg(spec: dict[str, object]) -> str:
    rng = random.Random(spec["seed"])
    width, height = spec["size"]["width"], spec["size"]["height"]
    colors = spec["palette"]
    makers = {
        "field": field_marks,
        "grid": grid_marks,
        "orbit": orbit_marks,
        "stack": stack_marks,
    }
    marks = makers[spec["motif"]](rng, spec)
    body = "\n  ".join(marks + text_marks(spec))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(spec["title"])}">\n'
        f'  <rect width="100%" height="100%" fill="#{colors["bg"]}"/>\n'
        f'  {body}\n'
        '</svg>\n'
    )


def convert(output: Path, converter: str) -> Path | None:
    if not converter.strip():
        return None
    target = output.with_suffix(".png")
    command = shlex.split(converter)
    rendered = [target.as_posix() if part == "{output}" else output.as_posix() if part == "{input}" else part for part in command]
    result = subprocess.run(rendered, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"converter failed: {result.stderr.strip() or result.stdout.strip()}")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--convert", action="store_true", help="Convert SVG with config.converter")
    args = parser.parse_args()
    try:
        spec = validate_spec(json.loads(args.spec.read_text(encoding="utf-8")))
        config = load_config(args.config)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(build_svg(spec), encoding="utf-8")
        print(f"svg_path={args.output.resolve()}")
        if args.convert:
            target = convert(args.output, str(config.get("converter", "")))
            if target is None:
                print("convert skipped: no converter configured", file=sys.stderr)
                return 1
            print(f"preview_path={target.resolve()}")
    except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"canvas error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
