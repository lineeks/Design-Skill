#!/usr/bin/env python3
"""Print slide text and speaker notes from a PPTX package as markdown."""

from __future__ import annotations

import argparse
import posixpath
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
SLIDE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
NOTES_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"


def rid_key(name: str) -> str:
    return f"{{{R_NS}}}id"


def load_rels(archive: zipfile.ZipFile, part: str) -> dict[str, tuple[str, str]]:
    folder, filename = posixpath.split(part)
    rels_path = posixpath.join(folder, "_rels", filename + ".rels")
    if rels_path not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read(rels_path))
    output: dict[str, tuple[str, str]] = {}
    for node in root.findall(f"{{{PKG_REL_NS}}}Relationship"):
        target = node.get("Target", "")
        resolved = target.lstrip("/") if target.startswith("/") else posixpath.normpath(
            posixpath.join(folder, target)
        )
        output[node.get("Id", "")] = (node.get("Type", ""), resolved)
    return output


def slide_order(archive: zipfile.ZipFile) -> list[str]:
    root = ET.fromstring(archive.read("ppt/presentation.xml"))
    rels = load_rels(archive, "ppt/presentation.xml")
    slides: list[str] = []
    for node in root.findall(f".//{{{P_NS}}}sldId"):
        target = rels.get(node.get(rid_key("id"), ""), ("", ""))[1]
        if target:
            slides.append(target)
    if not slides:
        slides = sorted(
            name for name in archive.namelist()
            if name.startswith("ppt/slides/slide") and name.endswith(".xml")
        )
    return slides


def part_text(archive: zipfile.ZipFile, part: str) -> str:
    if part not in archive.namelist():
        return ""
    root = ET.fromstring(archive.read(part))
    chunks: list[str] = []
    for para in root.findall(f".//{{{A_NS}}}p"):
        text = "".join(node.text or "" for node in para.findall(f".//{{{A_NS}}}t"))
        if text.strip():
            chunks.append(text)
    return "\n".join(chunks)


def inspect(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        slides = slide_order(archive)
        print(f"# {path.name}")
        print()
        print(f"Slides: {len(slides)}")
        print()
        for index, slide in enumerate(slides, start=1):
            print(f"<!-- Slide number: {index} -->")
            print(part_text(archive, slide) or "(no text)")
            rels = load_rels(archive, slide)
            for rel_type, target in rels.values():
                if rel_type == NOTES_REL:
                    note_text = part_text(archive, target)
                    if note_text:
                        print()
                        print("<!-- Speaker notes -->")
                        print(note_text)
            print()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, help="PPTX file to inspect")
    args = parser.parse_args()
    try:
        return inspect(args.deck)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f"inspect error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
