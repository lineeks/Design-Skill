#!/usr/bin/env python3
"""Validate PPTX package structure, text fit heuristics, and contrast."""

from __future__ import annotations

import argparse
import posixpath
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

DEFAULT_CONFIG = {"min_body_pt": 14, "min_caption_pt": 10, "min_contrast_ratio": 4.5}
PLACEHOLDER_MARKERS = ("lorem ipsum", "todo", "[insert", "xxxx", "this page layout")


def load_config(path: Path | None) -> dict[str, float]:
    import json

    config = dict(DEFAULT_CONFIG)
    if path:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        config.update(data)
    return config


def srgb(value: str) -> tuple[int, int, int] | None:
    color = value.strip().lstrip("#")
    if len(color) != 6:
        return None
    try:
        return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def luminance(rgb: tuple[int, int, int]) -> float:
    channels = []
    for channel in rgb:
        scaled = channel / 255
        channels.append(scaled / 12.92 if scaled <= 0.03928 else ((scaled + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(one: tuple[int, int, int], two: tuple[int, int, int]) -> float:
    l1, l2 = luminance(one), luminance(two)
    high, low = max(l1, l2), min(l1, l2)
    return (high + 0.05) / (low + 0.05)


def resolve_target(folder: str, target: str) -> str:
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(folder, target))


def relationship_targets(archive: zipfile.ZipFile, part: str) -> list[str]:
    folder, filename = posixpath.split(part)
    rels_path = posixpath.join(folder, "_rels", filename + ".rels")
    if rels_path not in archive.namelist():
        return []
    root = ET.fromstring(archive.read(rels_path))
    targets: list[str] = []
    for node in root.findall(f"{{{PKG_REL_NS}}}Relationship"):
        if node.get("TargetMode") == "External":
            continue
        targets.append(resolve_target(folder, node.get("Target", "")))
    return targets


def validate(path: Path, config: dict[str, float]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        bad = archive.testzip()
        if bad:
            return [f"corrupt ZIP member: {bad}"], warnings

        if "[Content_Types].xml" not in names:
            errors.append("missing [Content_Types].xml")
        else:
            types = ET.fromstring(archive.read("[Content_Types].xml"))
            declared = {node.get("PartName", "").lstrip("/") for node in types.findall(f"{{{CT_NS}}}Override")}
            for part in names:
                if part.startswith("ppt/") and part.endswith(".xml") and not part.endswith(".rels"):
                    if part not in declared:
                        errors.append(f"missing content type override: {part}")

        xml_parts = [name for name in names if name.endswith(".xml") or name.endswith(".rels")]
        for part in xml_parts:
            try:
                ET.fromstring(archive.read(part))
            except ET.ParseError as exc:
                errors.append(f"malformed XML in {part}: {exc}")

        min_body = float(config["min_body_pt"])
        min_caption = float(config["min_caption_pt"])
        min_ratio = float(config["min_contrast_ratio"])
        slide_parts = sorted(
            name for name in names
            if name.startswith("ppt/slides/slide") and name.endswith(".xml")
        )
        if not slide_parts:
            errors.append("no slides found")
        for part in slide_parts:
            root = ET.fromstring(archive.read(part))
            bg_color = "FFFFFF"
            bg = root.find(f".//{{{P_NS}}}bg")
            if bg is not None:
                colors = bg.findall(f".//{{{A_NS}}}srgbClr")
                if colors:
                    bg_color = colors[0].get("val", bg_color)
            bg_rgb = srgb(bg_color) or (255, 255, 255)
            texts = [node.text or "" for node in root.findall(f".//{{{A_NS}}}t")]
            joined = " ".join(texts).lower()
            for marker in PLACEHOLDER_MARKERS:
                if marker in joined:
                    errors.append(f"{part}: leftover placeholder text ({marker})")
            small_runs: list[tuple[str, float]] = []
            for run in root.findall(f".//{{{A_NS}}}r"):
                text = "".join(node.text or "" for node in run.findall(f"{{{A_NS}}}t"))
                r_pr = run.find(f"{{{A_NS}}}rPr")
                if r_pr is None or not text.strip():
                    continue
                size = int(r_pr.get("sz", "1800")) / 100
                colors = r_pr.findall(f".//{{{A_NS}}}srgbClr")
                color = colors[0].get("val", "000000") if colors else "000000"
                rgb = srgb(color)
                if rgb and contrast_ratio(rgb, bg_rgb) < min_ratio:
                    errors.append(f"{part}: low contrast text {color!r} on {bg_color!r}")
                if size < min_body:
                    small_runs.append((text, size))
            for text, size in small_runs:
                if size < min_caption:
                    errors.append(f"{part}: text below caption floor: {size:g}pt")
                elif len(text) > 60:
                    warnings.append(f"{part}: long small text may overflow")

        for part in xml_parts:
            for target in relationship_targets(archive, part):
                if target not in names:
                    errors.append(f"{part}: missing relationship target {target}")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, help="PPTX file to validate")
    parser.add_argument("--original", type=Path, help="Baseline template (accepted for compatibility)")
    parser.add_argument("--config", type=Path, help="Optional JSON config override")
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        errors, warnings = validate(args.deck, config)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f"validate error: {exc}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        print(f"FAILED: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(f"ok: {args.deck} passed structural validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
