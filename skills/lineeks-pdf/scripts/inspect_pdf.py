#!/usr/bin/env python3
"""Inspect PDF structure with the Python standard library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pdf_common import (
    METADATA_KEYS,
    detect_encrypted,
    detect_header,
    detect_page_count,
    find_eof,
    read_pdf_bytes,
)

BASE_FONT_RE = re.compile(rb"/BaseFont\s*/([A-Za-z0-9+\-]+)")
IMAGE_RE = re.compile(rb"/Subtype\s*/Image\b")
ANNOT_RE = re.compile(rb"/Annots\b")
WIDGET_RE = re.compile(rb"/Subtype\s*/Widget\b|/FT\s*/([A-Za-z]+)")
STREAM_RE = re.compile(rb"/Filter\s*/FlateDecode")


def decode_pdf_string(value: bytes) -> str:
    text = value.decode("latin-1", errors="replace")
    text = re.sub(r"\\([nrt\\()])", lambda m: {"n": "\n", "r": "\r", "t": "\t"}.get(m.group(1), m.group(1)), text)
    return text


def find_metadata(data: bytes) -> dict[str, str]:
    result: dict[str, str] = {}
    for key in METADATA_KEYS:
        match = re.search(rb"/" + key.encode("ascii") + rb"\s*\(([^)]{0,512})\)", data)
        if match:
            result[key] = decode_pdf_string(match.group(1))
    return result


def inspect(path: Path) -> dict[str, object]:
    data = read_pdf_bytes(path)
    fonts = sorted({name.decode("ascii") for name in BASE_FONT_RE.findall(data)})
    widgets = len(WIDGET_RE.findall(data))
    form_fields = widgets or len(re.findall(rb"/AcroForm\b", data))
    return {
        "file": str(path.resolve()),
        "size_bytes": len(data),
        "header_version": detect_header(data),
        "eof_marker": find_eof(data),
        "encrypted": detect_encrypted(data),
        "page_objects_estimate": detect_page_count(data),
        "metadata": find_metadata(data),
        "fonts": fonts,
        "image_objects_estimate": len(IMAGE_RE.findall(data)),
        "annotation_arrays_estimate": len(ANNOT_RE.findall(data)),
        "form_fields_estimate": form_fields,
        "flate_streams_estimate": len(STREAM_RE.findall(data)),
        "notes": [
            "Counts are raw-object estimates; compressed object streams may hide content.",
            "This inspector does not decode page content or text.",
        ],
    }


def markdown(result: dict[str, object]) -> str:
    lines = [
        f"# {Path(str(result['file'])).name}",
        "",
        f"- Header: PDF {result['header_version']}",
        f"- Size: {result['size_bytes']} bytes",
        f"- EOF marker: {'yes' if result['eof_marker'] else 'no'}",
        f"- Encrypted: {'yes' if result['encrypted'] else 'no'}",
        f"- Page objects (estimate): {result['page_objects_estimate']}",
        f"- Image objects (estimate): {result['image_objects_estimate']}",
        f"- Annotation arrays (estimate): {result['annotation_arrays_estimate']}",
        f"- Form fields (estimate): {result['form_fields_estimate']}",
        f"- Flate streams (estimate): {result['flate_streams_estimate']}",
        "",
        "## Metadata",
    ]
    metadata = result["metadata"]
    if metadata:
        lines += [f"- {key}: {value}" for key, value in metadata.items()]
    else:
        lines.append("- none found")
    lines += ["", "## Fonts"]
    fonts = result["fonts"]
    lines += [f"- {font}" for font in fonts] if fonts else ["- none found"]
    lines += ["", "## Notes"]
    lines += [f"- {note}" for note in result["notes"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--format", choices=("md", "json"), default="md")
    args = parser.parse_args()
    try:
        result = inspect(args.pdf)
    except (OSError, ValueError) as exc:
        print(f"inspect error: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2, ensure_ascii=False) if args.format == "json" else markdown(result)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
