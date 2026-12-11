#!/usr/bin/env python3
"""Validate PDF structure with the Python standard library."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pdf_common import (
    detect_encrypted,
    detect_header,
    detect_page_count,
    find_eof,
    read_pdf_bytes,
)

DEFAULT_CONFIG = {"min_pages": 1, "max_file_size_mb": 100}


def load_config(path: Path | None) -> dict[str, object]:
    config = dict(DEFAULT_CONFIG)
    if path:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        config.update(data)
    return config


def validate(path: Path, config: dict[str, object]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    data = read_pdf_bytes(path)
    header = detect_header(data)
    if header == "unknown":
        errors.append("missing or invalid %PDF header")
    elif not header.startswith("1."):
        warnings.append(f"unusual PDF header version {header}")
    if not find_eof(data):
        errors.append("missing %%EOF marker near end of file")
    if detect_encrypted(data):
        warnings.append("PDF is encrypted; content checks are limited")
    pages = detect_page_count(data)
    min_pages = int(config["min_pages"])
    if pages < min_pages:
        errors.append(f"found {pages} raw page objects, expected at least {min_pages}")
    if not pages:
        warnings.append("no raw page objects found; content may be in object streams")
    max_bytes = int(float(config["max_file_size_mb"]) * 1024 * 1024)
    if len(data) > max_bytes:
        warnings.append(f"file is larger than {config['max_file_size_mb']} MB")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--min-pages", type=int, help="Override config.min_pages")
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        if args.min_pages is not None:
            config["min_pages"] = args.min_pages
        errors, warnings = validate(args.pdf, config)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"validate error: {exc}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        print(f"FAILED: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(f"ok: {args.pdf} passed structural validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
