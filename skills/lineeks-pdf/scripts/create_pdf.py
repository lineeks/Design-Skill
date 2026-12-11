#!/usr/bin/env python3
"""Create simple vector PDFs from a JSON spec using only the standard library."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pdf_common import (
    PAGE_SIZES,
    STANDARD_FONTS,
    hex_to_rgb,
    pdf_escape,
    render_number,
)


def resolve_page_size(value: object) -> tuple[float, float]:
    if isinstance(value, str):
        if value.upper() not in PAGE_SIZES:
            raise ValueError(f"unknown page size: {value!r}")
        return PAGE_SIZES[value.upper()]
    if isinstance(value, dict):
        width = float(value.get("width", 0))
        height = float(value.get("height", 0))
        if width <= 0 or height <= 0:
            raise ValueError("custom page size needs positive width and height")
        return width, height
    raise ValueError("page size must be a name or an object")


def color_operator(color: object, stroke: bool = False) -> str:
    r, g, b = hex_to_rgb(color)
    values = " ".join(render_number(value) for value in (r, g, b))
    return f"{values} {'RG' if stroke else 'rg'}"


def ellipse_operators(x: float, y: float, w: float, h: float) -> str:
    if w <= 0 or h <= 0:
        raise ValueError("ellipse needs positive width and height")
    cx = x + w / 2
    cy = y + h / 2
    k = 0.5522847498
    rx = w / 2 * k
    ry = h / 2 * k
    return (
        f"{render_number(cx + w / 2)} {render_number(cy)} m\n"
        f"{render_number(cx + w / 2)} {render_number(cy + ry)} "
        f"{render_number(cx + rx)} {render_number(cy + h / 2)} "
        f"{render_number(cx)} {render_number(cy + h / 2)} c\n"
        f"{render_number(cx - rx)} {render_number(cy + h / 2)} "
        f"{render_number(cx - w / 2)} {render_number(cy + ry)} "
        f"{render_number(cx - w / 2)} {render_number(cy)} c\n"
        f"{render_number(cx - w / 2)} {render_number(cy - ry)} "
        f"{render_number(cx - rx)} {render_number(cy - h / 2)} "
        f"{render_number(cx)} {render_number(cy - h / 2)} c\n"
        f"{render_number(cx + rx)} {render_number(cy - h / 2)} "
        f"{render_number(cx + w / 2)} {render_number(cy - ry)} "
        f"{render_number(cx + w / 2)} {render_number(cy)} c\n"
        "h"
    )


def build_content(page: dict[str, object], used_fonts: set[str]) -> bytes:
    width, height = resolve_page_size(page.get("size", "A4"))
    commands: list[str] = ["q"]
    background = page.get("background")
    if background is not None:
        commands.append(color_operator(background))
        commands.append(f"0 0 {render_number(width)} {render_number(height)} re f")
    items = page.get("items", [])
    if not isinstance(items, list):
        raise ValueError("page.items must be a list")
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"item {index} must be an object")
        kind = item.get("type")
        if kind == "rect":
            commands.append(color_operator(item.get("fill", "000000")))
            commands.append(
                f"{render_number(item['x'])} {render_number(item['y'])} "
                f"{render_number(item['w'])} {render_number(item['h'])} re f"
            )
        elif kind == "ellipse":
            commands.append(color_operator(item.get("fill", "000000")))
            commands.append(ellipse_operators(
                float(item["x"]), float(item["y"]), float(item["w"]), float(item["h"])
            ))
            commands.append("f")
        elif kind == "line":
            commands.append(color_operator(item.get("color", "000000"), stroke=True))
            commands.append(f"{render_number(item.get('width', 1))} w")
            commands.append(
                f"{render_number(item['x1'])} {render_number(item['y1'])} m "
                f"{render_number(item['x2'])} {render_number(item['y2'])} l S"
            )
        elif kind == "text":
            font = str(item.get("font", "Helvetica"))
            if font not in STANDARD_FONTS:
                raise ValueError(f"unsupported font: {font!r}")
            used_fonts.add(font)
            size = float(item.get("size", 12))
            if size <= 0:
                raise ValueError("text size must be positive")
            commands.append(color_operator(item.get("color", "000000")))
            commands.append(
                f"BT /{STANDARD_FONTS[font]} {render_number(size)} Tf "
                f"{render_number(item['x'])} {render_number(item['y'])} Td "
                f"({pdf_escape(str(item.get('text', '')))}) Tj ET"
            )
        else:
            raise ValueError(f"item {index}: unknown type {kind!r}")
    commands.append("Q")
    return ("\n".join(commands) + "\n").encode("latin-1", errors="replace")


def build_pdf(spec: dict[str, object]) -> bytes:
    pages = spec.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError("spec.pages must be a non-empty list")
    used_fonts: set[str] = set()
    contents = [build_content(page, used_fonts) for page in pages]
    sizes = [resolve_page_size(page.get("size", "A4")) for page in pages]

    font_start = 4 + len(pages) * 2
    font_ids = {font: font_start + index for index, font in enumerate(sorted(used_fonts))}
    objects: dict[int, bytes] = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: (
            f"<< /Type /Pages /Count {len(pages)} /Kids ["
            + " ".join(f"{4 + i * 2} 0 R" for i in range(len(pages)))
            + "] >>"
        ).encode("ascii"),
        3: (
            "<< /Title (" + pdf_escape(str(spec.get("title", "Untitled"))) + ") "
            "/Author (" + pdf_escape(str(spec.get("author", "Lineeks"))) + ") "
            "/Creator (lineeks-pdf) /Producer (lineeks-pdf) >>"
        ).encode("latin-1"),
    }
    font_resources = " ".join(
        f"/{STANDARD_FONTS[font]} {font_id} 0 R" for font, font_id in sorted(font_ids.items())
    )
    for index, content in enumerate(contents):
        width, height = sizes[index]
        page_id = 4 + index * 2
        content_id = page_id + 1
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {render_number(width)} "
            f"{render_number(height)}] /Resources << /Font << {font_resources} >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("ascii")
        objects[content_id] = (
            f"<< /Length {len(content)} >>\nstream\n".encode("ascii")
            + content + b"endstream"
        )
    for font, font_id in font_ids.items():
        objects[font_id] = (
            f"<< /Type /Font /Subtype /Type1 /BaseFont /{font} /Encoding /WinAnsiEncoding >>"
        ).encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: dict[int, int] = {}
    for obj_id in sorted(objects):
        offsets[obj_id] = len(out)
        out += f"{obj_id} 0 obj\n".encode("ascii")
        out += objects[obj_id]
        out += b"\nendobj\n"
    xref_pos = len(out)
    max_id = max(objects)
    out += f"xref\n0 {max_id + 1}\n".encode("ascii")
    out += b"0000000000 65535 f \n"
    for obj_id in range(1, max_id + 1):
        if obj_id in offsets:
            out += f"{offsets[obj_id]:010d} 00000 n \n".encode("ascii")
        else:
            out += b"0000000000 65535 f \n"
    out += (
        f"trailer\n<< /Size {max_id + 1} /Root 1 0 R /Info 3 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n"
    ).encode("ascii")
    return bytes(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True, help="UTF-8 JSON PDF spec")
    parser.add_argument("--output", type=Path, required=True, help="Output PDF path")
    args = parser.parse_args()
    try:
        data = json.loads(args.spec.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("spec must be a JSON object")
        result = build_pdf(data)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(result)
    except (OSError, ValueError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"spec error: {exc}", file=sys.stderr)
        return 2
    print(f"output_path={args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
