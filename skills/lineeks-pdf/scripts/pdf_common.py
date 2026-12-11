#!/usr/bin/env python3
"""Shared helpers for PDF inspection, validation, and generation."""

from __future__ import annotations

import re
from pathlib import Path

PDF_HEADER_RE = re.compile(rb"%PDF-(\d\.\d)")
EOF_RE = re.compile(rb"%%EOF\s*$")
STARTXREF_RE = re.compile(rb"startxref\s+(\d+)")
PAGE_RE = re.compile(rb"/Type\s*/Page\b(?!s)")
ENCRYPT_RE = re.compile(rb"/Encrypt\b")
METADATA_KEYS = ("Title", "Author", "Subject", "Creator", "Producer", "CreationDate", "ModDate")

PAGE_SIZES = {
    "A4": (595.28, 841.89),
    "LETTER": (612.0, 792.0),
}
STANDARD_FONTS = {
    "Helvetica": "F1",
    "Helvetica-Bold": "F2",
    "Courier": "F3",
    "Courier-Bold": "F4",
    "Times-Roman": "F5",
    "Times-Bold": "F6",
}


def hex_to_rgb(value: object) -> tuple[float, float, float]:
    if not isinstance(value, str):
        raise ValueError(f"color must be a string, got {type(value).__name__}")
    color = value.strip().lstrip("#")
    if len(color) != 6:
        raise ValueError(f"color must be six hex digits: {value!r}")
    try:
        channels = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError as exc:
        raise ValueError(f"color must be six hex digits: {value!r}") from exc
    return channels[0], channels[1], channels[2]


def pdf_escape(text: str) -> str:
    """Escape a PDF literal string; reject characters standard fonts cannot show."""
    out: list[str] = []
    for char in text:
        code = ord(char)
        if code > 255:
            raise ValueError(f"unsupported character U+{code:04X} in text: {char!r}")
        if char in ("\\", "(", ")"):
            out.append("\\" + char)
        elif char == "\n":
            out.append("\\n")
        elif char == "\r":
            out.append("\\r")
        elif char == "\t":
            out.append("\\t")
        elif code < 32 and char not in "\n\r\t":
            raise ValueError(f"unsupported control character U+{code:04X}")
        else:
            out.append(char)
    return "".join(out)


def read_pdf_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if not data.startswith(b"%PDF-"):
        raise ValueError("missing %PDF header")
    return data


def detect_header(data: bytes) -> str:
    match = PDF_HEADER_RE.search(data[:1024])
    return match.group(1).decode("ascii") if match else "unknown"


def detect_page_count(data: bytes) -> int:
    return len(PAGE_RE.findall(data))


def detect_encrypted(data: bytes) -> bool:
    return bool(ENCRYPT_RE.search(data))


def find_eof(data: bytes) -> bool:
    return bool(EOF_RE.search(data[-2048:]))


def render_number(value: float) -> str:
    return f"{float(value):.2f}".rstrip("0").rstrip(".") or "0"
