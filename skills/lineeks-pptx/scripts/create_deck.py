#!/usr/bin/env python3
"""Create a structured PowerPoint deck from a JSON spec using only stdlib."""

from __future__ import annotations

import argparse
import html
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

EMU_PER_INCH = 914400
PT_TO_EMU = 12700

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

for prefix, uri in {
    "p": P_NS,
    "a": A_NS,
    "r": R_NS,
}.items():
    ET.register_namespace(prefix, uri)

DEFAULT_CONFIG: dict[str, object] = {
    "slide_width_emu": 12192000,
    "slide_height_emu": 6858000,
    "safe_fonts": ["Arial", "Calibri", "Cambria", "Times New Roman", "Courier New"],
    "min_body_pt": 14,
    "min_caption_pt": 10,
    "min_contrast_ratio": 4.5,
}

DEFAULT_THEME: dict[str, str] = {
    "name": "Ocean Depths",
    "bg": "FFFFFF",
    "surface": "F2F6F7",
    "text": "17242E",
    "muted": "526675",
    "accent": "1F5E70",
    "accent2": "0E7C6B",
    "inverse": "FFFFFF",
    "heading_font": "Cambria",
    "body_font": "Calibri",
}

THEME_KEYS = tuple(DEFAULT_THEME)
SLIDE_LAYOUTS = {"title", "section", "content", "statement", "comparison", "timeline"}


def load_config(path: Path | None) -> dict[str, object]:
    config = dict(DEFAULT_CONFIG)
    if path:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        config.update(data)
    return config


def normalize_hex(value: object, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a hex color string")
    color = value.strip().lstrip("#").upper()
    if len(color) != 6 or any(ch not in "0123456789ABCDEF" for ch in color):
        raise ValueError(f"{field} must be a 6-digit hex color, got {value!r}")
    return color


def emu(value: float) -> int:
    return int(round(value * EMU_PER_INCH))


def qn(namespace: str, local: str) -> str:
    return f"{{{namespace}}}{local}"


def p_el(local: str, **attrs: object) -> ET.Element:
    node = ET.Element(qn(P_NS, local))
    for key, value in attrs.items():
        node.set(key, str(value))
    return node


def a_el(local: str, **attrs: object) -> ET.Element:
    node = ET.Element(qn(A_NS, local))
    for key, value in attrs.items():
        node.set(key, str(value))
    return node


def r_attr(rid: str) -> str:
    return f"{{{R_NS}}}id"


def xml_bytes(root: ET.Element) -> bytes:
    return b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + ET.tostring(
        root, encoding="utf-8"
    )


def rels_bytes(relations: list[tuple[str, str, str, bool]]) -> bytes:
    root = ET.Element(qn("http://schemas.openxmlformats.org/package/2006/relationships", "Relationships"))
    for rid, rel_type, target, external in relations:
        node = ET.SubElement(root, qn("http://schemas.openxmlformats.org/package/2006/relationships", "Relationship"))
        node.set("Id", rid)
        node.set("Type", rel_type)
        node.set("Target", target)
        if external:
            node.set("TargetMode", "External")
    return xml_bytes(root)


def solid_fill(parent: ET.Element, color: str) -> ET.Element:
    fill = a_el("solidFill")
    ET.SubElement(fill, qn(A_NS, "srgbClr"), val=color)
    parent.append(fill)
    return fill


def no_fill(parent: ET.Element) -> None:
    parent.append(a_el("noFill"))


def shape_frame(
    slide: ET.Element,
    shape_id: int,
    name: str,
    x: int,
    y: int,
    w: int,
    h: int,
    fill: str | None,
    geometry: str = "rect",
) -> ET.Element:
    sp = ET.SubElement(slide, qn(P_NS, "sp"))
    nv = ET.SubElement(sp, qn(P_NS, "nvSpPr"))
    ET.SubElement(nv, qn(P_NS, "cNvPr"), id=str(shape_id), name=name)
    ET.SubElement(nv, qn(P_NS, "cNvSpPr"))
    ET.SubElement(nv, qn(P_NS, "nvPr"))

    sp_pr = ET.SubElement(sp, qn(P_NS, "spPr"))
    xfrm = ET.SubElement(sp_pr, qn(A_NS, "xfrm"))
    ET.SubElement(xfrm, qn(A_NS, "off"), x=str(x), y=str(y))
    ET.SubElement(xfrm, qn(A_NS, "ext"), cx=str(w), cy=str(h))
    geom = ET.SubElement(sp_pr, qn(A_NS, "prstGeom"), prst=geometry)
    ET.SubElement(geom, qn(A_NS, "avLst"))
    if fill:
        solid_fill(sp_pr, fill)
    else:
        no_fill(sp_pr)
    line = ET.SubElement(sp_pr, qn(A_NS, "ln"))
    no_fill(line)
    return sp


def add_text(
    slide: ET.Element,
    shape_id: int,
    name: str,
    text: str,
    x: int,
    y: int,
    w: int,
    h: int,
    size: int,
    color: str,
    font: str,
    *,
    bold: bool = False,
    align: str = "l",
    anchor: str = "ctr",
    fill: str | None = None,
    bullets: bool = False,
    line_spacing: int = 120,
) -> ET.Element:
    sp = shape_frame(slide, shape_id, name, x, y, w, h, fill)
    nv_sp_pr = sp.find(qn(P_NS, "nvSpPr"))
    if nv_sp_pr is not None:
        c_nv_sp_pr = nv_sp_pr.find(qn(P_NS, "cNvSpPr"))
        if c_nv_sp_pr is not None:
            c_nv_sp_pr.set("txBox", "1")

    tx_body = ET.SubElement(sp, qn(P_NS, "txBody"))
    body_pr = ET.SubElement(
        tx_body,
        qn(A_NS, "bodyPr"),
        wrap="square",
        lIns="0",
        tIns="0",
        rIns="0",
        bIns="0",
        anchor=anchor,
    )
    ET.SubElement(body_pr, qn(A_NS, "normAutofit"), fontScale="100000", lnSpcReduction="0")
    ET.SubElement(tx_body, qn(A_NS, "lstStyle"))

    lines = text.split("\n")
    for line in lines:
        para = ET.SubElement(tx_body, qn(A_NS, "p"))
        p_pr = ET.SubElement(para, qn(A_NS, "pPr"), algn=align)
        if bullets:
            p_pr.set("marL", str(emu(0.28)))
            p_pr.set("indent", str(-emu(0.18)))
            ET.SubElement(p_pr, qn(A_NS, "buChar"), char="•")
        ET.SubElement(p_pr, qn(A_NS, "lnSpc")).append(
            ET.Element(qn(A_NS, "spcPct"), val=str(int(line_spacing * 1000)))
        )
        run = ET.SubElement(para, qn(A_NS, "r"))
        r_pr = ET.SubElement(
            run,
            qn(A_NS, "rPr"),
            lang="en-US",
            sz=str(int(size * 100)),
            b="1" if bold else "0",
            dirty="0",
        )
        solid_fill(r_pr, color)
        ET.SubElement(r_pr, qn(A_NS, "latin"), typeface=font)
        ET.SubElement(run, qn(A_NS, "t")).text = line
    return shape_id


def build_theme_xml(theme: dict[str, str]) -> bytes:
    root = ET.Element(qn(A_NS, "theme"), name=theme["name"])
    elements = ET.SubElement(root, qn(A_NS, "themeElements"))

    clr = ET.SubElement(elements, qn(A_NS, "clrScheme"), name=theme["name"])
    color_slots = {
        "dk1": theme["text"],
        "lt1": theme["bg"],
        "dk2": theme["accent"],
        "lt2": theme["surface"],
        "accent1": theme["accent"],
        "accent2": theme["accent2"],
        "accent3": theme["muted"],
        "accent4": theme["inverse"],
        "accent5": theme["surface"],
        "accent6": theme["text"],
        "hlink": theme["accent2"],
        "folHlink": theme["accent"],
    }
    for slot, color in color_slots.items():
        wrapper = ET.SubElement(clr, qn(A_NS, slot))
        ET.SubElement(wrapper, qn(A_NS, "srgbClr"), val=color)

    fonts = ET.SubElement(elements, qn(A_NS, "fontScheme"), name=theme["name"])
    for tag, face in (("majorFont", theme["heading_font"]), ("minorFont", theme["body_font"])):
        wrapper = ET.SubElement(fonts, qn(A_NS, tag))
        ET.SubElement(wrapper, qn(A_NS, "latin"), typeface=face)
        ET.SubElement(wrapper, qn(A_NS, "ea"), typeface="")
        ET.SubElement(wrapper, qn(A_NS, "cs"), typeface="")

    fmt = ET.SubElement(elements, qn(A_NS, "fmtScheme"), name="Lineeks")
    for tag in ("fillStyleLst", "lnStyleLst", "effectStyleLst", "bgFillStyleLst"):
        wrapper = ET.SubElement(fmt, qn(A_NS, tag))
        if tag == "fillStyleLst":
            for color in (theme["bg"], theme["surface"], theme["accent"]):
                fill = ET.SubElement(wrapper, qn(A_NS, "solidFill"))
                ET.SubElement(fill, qn(A_NS, "srgbClr"), val=color)
        elif tag == "lnStyleLst":
            for _ in range(3):
                line = ET.SubElement(wrapper, qn(A_NS, "ln"), w="6350")
                fill = ET.SubElement(line, qn(A_NS, "solidFill"))
                ET.SubElement(fill, qn(A_NS, "srgbClr"), val=theme["text"])
        elif tag == "effectStyleLst":
            for _ in range(3):
                ET.SubElement(wrapper, qn(A_NS, "effectStyle"))
        else:
            for color in (theme["bg"], theme["surface"], theme["accent"]):
                fill = ET.SubElement(wrapper, qn(A_NS, "solidFill"))
                ET.SubElement(fill, qn(A_NS, "srgbClr"), val=color)

    ET.SubElement(root, qn(A_NS, "objectDefaults"))
    ET.SubElement(root, qn(A_NS, "extraClrSchemeLst"))
    return xml_bytes(root)


def group_shape_tree(parent: ET.Element) -> ET.Element:
    tree = ET.SubElement(parent, qn(P_NS, "spTree"))
    nv = ET.SubElement(tree, qn(P_NS, "nvGrpSpPr"))
    ET.SubElement(nv, qn(P_NS, "cNvPr"), id="1", name="")
    ET.SubElement(nv, qn(P_NS, "cNvGrpSpPr"))
    ET.SubElement(nv, qn(P_NS, "nvPr"))
    grp = ET.SubElement(tree, qn(P_NS, "grpSpPr"))
    xfrm = ET.SubElement(grp, qn(A_NS, "xfrm"))
    ET.SubElement(xfrm, qn(A_NS, "off"), x="0", y="0")
    ET.SubElement(xfrm, qn(A_NS, "ext"), cx="0", cy="0")
    ET.SubElement(xfrm, qn(A_NS, "chOff"), x="0", y="0")
    ET.SubElement(xfrm, qn(A_NS, "chExt"), cx="0", cy="0")
    return tree


def build_slide_master_xml(theme: dict[str, str]) -> bytes:
    root = p_el("sldMaster")
    c_sld = ET.SubElement(root, qn(P_NS, "cSld"))
    group_shape_tree(c_sld)
    ET.SubElement(
        root,
        qn(P_NS, "clrMap"),
        accent1="accent1", accent2="accent2", accent3="accent3", accent4="accent4",
        accent5="accent5", accent6="accent6", bg1="lt1", bg2="lt2",
        folHlink="folHlink", hlink="hlink", tx1="dk1", tx2="dk2",
    )
    layouts = ET.SubElement(root, qn(P_NS, "sldLayoutIdLst"))
    ET.SubElement(layouts, qn(P_NS, "sldLayoutId"), id="2147483649", **{r_attr("rId1"): "rId1"})

    tx_styles = ET.SubElement(root, qn(P_NS, "txStyles"))
    for tag in ("titleStyle", "bodyStyle", "otherStyle"):
        style = ET.SubElement(tx_styles, qn(P_NS, tag))
        lvl = ET.SubElement(style, qn(A_NS, "lvl1pPr"))
        ET.SubElement(lvl, qn(A_NS, "defRPr"), sz="1800")
    return xml_bytes(root)


def build_slide_layout_xml(theme: dict[str, str]) -> bytes:
    root = p_el("sldLayout", type="blank", preserve="1")
    c_sld = ET.SubElement(root, qn(P_NS, "cSld"), name="Blank")
    group_shape_tree(c_sld)
    override = ET.SubElement(root, qn(P_NS, "clrMapOvr"))
    ET.SubElement(override, qn(A_NS, "masterClrMapping"))
    return xml_bytes(root)


def build_notes_master_xml() -> bytes:
    root = p_el("notesMaster")
    c_sld = ET.SubElement(root, qn(P_NS, "cSld"))
    group_shape_tree(c_sld)
    ET.SubElement(
        root,
        qn(P_NS, "clrMap"),
        accent1="accent1", accent2="accent2", accent3="accent3", accent4="accent4",
        accent5="accent5", accent6="accent6", bg1="lt1", bg2="lt2",
        folHlink="folHlink", hlink="hlink", tx1="dk1", tx2="dk2",
    )
    notes_style = ET.SubElement(root, qn(P_NS, "notesStyle"))
    lvl = ET.SubElement(notes_style, qn(A_NS, "lvl1pPr"))
    ET.SubElement(lvl, qn(A_NS, "defRPr"), sz="1200")
    return xml_bytes(root)


def build_presentation_xml(width: int, height: int, slide_count: int) -> bytes:
    root = p_el("presentation", saveSubsetFonts="1")
    masters = ET.SubElement(root, qn(P_NS, "sldMasterIdLst"))
    ET.SubElement(masters, qn(P_NS, "sldMasterId"), id="2147483648", **{r_attr("rId1"): "rId1"})
    notes = ET.SubElement(root, qn(P_NS, "notesMasterIdLst"))
    ET.SubElement(notes, qn(P_NS, "notesMasterId"), **{r_attr("rId2"): "rId2"})
    slides = ET.SubElement(root, qn(P_NS, "sldIdLst"))
    for index in range(slide_count):
        ET.SubElement(
            slides,
            qn(P_NS, "sldId"),
            id=str(256 + index),
            **{r_attr(f"rId{index + 3}"): f"rId{index + 3}"},
        )
    ET.SubElement(root, qn(P_NS, "sldSz"), cx=str(width), cy=str(height), type="screen16x9")
    ET.SubElement(root, qn(P_NS, "notesSz"), cx="6858000", cy="9144000")
    styles = ET.SubElement(root, qn(P_NS, "defaultTextStyle"))
    lvl = ET.SubElement(styles, qn(A_NS, "lvl1pPr"))
    ET.SubElement(lvl, qn(A_NS, "defRPr"), sz="1800")
    return xml_bytes(root)


def add_note(slide: ET.Element, note: str) -> ET.Element:
    root = p_el("notes")
    c_sld = ET.SubElement(root, qn(P_NS, "cSld"))
    tree = group_shape_tree(c_sld)
    add_text(
        tree,
        2,
        "Speaker Notes",
        note,
        emu(0.8),
        emu(0.8),
        emu(6.4),
        emu(6.0),
        12,
        "17242E",
        "Calibri",
        anchor="t",
    )
    return root


def resolve_theme(spec: dict[str, object], config: dict[str, object]) -> dict[str, str]:
    raw = spec.get("theme") or {}
    if not isinstance(raw, dict):
        raise ValueError("theme must be an object")
    theme = dict(DEFAULT_THEME)
    for key in THEME_KEYS:
        if key in raw:
            if key.endswith("_font"):
                if not isinstance(raw[key], str) or not raw[key].strip():
                    raise ValueError(f"theme.{key} must be a non-empty string")
                theme[key] = raw[key].strip()
            else:
                theme[key] = normalize_hex(raw[key], f"theme.{key}")
    safe_fonts = config.get("safe_fonts") or []
    if safe_fonts and theme["body_font"] not in safe_fonts:
        print(f"WARNING: body font {theme['body_font']!r} is not in safe_fonts", file=sys.stderr)
    return theme


def build_slide(
    spec: dict[str, object],
    theme: dict[str, str],
    width: int,
    height: int,
    index: int,
) -> tuple[bytes, str | None]:
    layout = str(spec.get("layout") or "content")
    if layout not in SLIDE_LAYOUTS:
        raise ValueError(f"slide {index + 1}: unknown layout {layout!r}")
    title = str(spec.get("title") or "Untitled slide")
    note = spec.get("note")
    if note is not None and not isinstance(note, str):
        raise ValueError(f"slide {index + 1}: note must be a string")

    margin = emu(0.7)
    root = p_el("sld")
    c_sld = ET.SubElement(root, qn(P_NS, "cSld"), name=f"Slide {index + 1}")
    bg = ET.SubElement(c_sld, qn(P_NS, "bg"))
    bg_pr = ET.SubElement(bg, qn(P_NS, "bgPr"))
    dark = layout in {"title", "section", "statement"}
    bg_color = theme["accent"] if dark else theme["bg"]
    solid_fill(bg_pr, bg_color)
    ET.SubElement(bg_pr, qn(A_NS, "effectLst"))
    tree = group_shape_tree(c_sld)
    text_color = theme["inverse"] if dark else theme["text"]
    heading = theme["heading_font"]
    body = theme["body_font"]
    shape_id = 2

    # Repeated motif: one deliberate visual element, not accent stripes.
    shape_frame(
        tree, shape_id, "Motif Circle",
        width - emu(1.7), height - emu(1.7), emu(2.6), emu(2.6),
        theme["accent2"] if dark else theme["surface"], "ellipse",
    )
    shape_id += 1

    if layout == "title":
        subtitle = str(spec.get("subtitle") or "")
        shape_id = add_text(
            tree, shape_id, "Kicker", "LINEEKS DECK",
            margin, emu(0.85), emu(4.0), emu(0.4), 12, text_color, body,
            bold=True, anchor="b",
        )
        shape_id = add_text(
            tree, shape_id, "Title", title,
            margin, emu(1.5), width - emu(3.0), emu(2.0), 44, text_color, heading,
            bold=True, anchor="ctr",
        )
        if subtitle:
            shape_id = add_text(
                tree, shape_id, "Subtitle", subtitle,
                margin, emu(3.7), width - emu(4.0), emu(1.0), 20, theme["inverse"], body,
                anchor="t",
            )
    elif layout == "section":
        section_no = str(spec.get("number") or f"{index:02d}")
        shape_id = add_text(
            tree, shape_id, "Section Number", section_no,
            margin, emu(1.3), emu(3.0), emu(1.5), 72, text_color, heading,
            bold=True, anchor="ctr",
        )
        shape_id = add_text(
            tree, shape_id, "Section Title", title,
            margin, emu(3.0), width - emu(3.0), emu(1.5), 36, text_color, heading,
            bold=True, anchor="ctr",
        )
    elif layout == "statement":
        quote = str(spec.get("quote") or title)
        shape_id = add_text(
            tree, shape_id, "Statement", quote,
            margin, emu(1.8), width - emu(3.2), emu(2.8), 36, text_color, heading,
            bold=True, anchor="ctr",
        )
        attribution = str(spec.get("attribution") or "")
        if attribution:
            shape_id = add_text(
                tree, shape_id, "Attribution", attribution,
                margin, emu(4.8), width - emu(3.2), emu(0.6), 14, text_color, body,
                anchor="t",
            )
    elif layout == "comparison":
        shape_id = add_text(
            tree, shape_id, "Title", title,
            margin, emu(0.6), width - emu(2.0), emu(0.8), 36, text_color, heading,
            bold=True, anchor="ctr",
        )
        columns = spec.get("columns") or []
        if not isinstance(columns, list) or len(columns) != 2:
            raise ValueError(f"slide {index + 1}: comparison needs exactly 2 columns")
        col_w = (width - margin * 2 - emu(0.4)) // 2
        for col_index, column in enumerate(columns):
            if not isinstance(column, dict):
                raise ValueError(f"slide {index + 1}: each column must be an object")
            x = margin + col_index * (col_w + emu(0.4))
            shape_frame(
                tree, shape_id, f"Column {col_index + 1}",
                x, emu(1.8), col_w, height - emu(2.8), theme["surface"], "roundRect",
            )
            shape_id += 1
            col_title = str(column.get("title") or f"Column {col_index + 1}")
            shape_id = add_text(
                tree, shape_id, f"Column {col_index + 1} Title", col_title,
                x + emu(0.35), emu(2.1), col_w - emu(0.7), emu(0.7), 22, theme["accent"], heading,
                bold=True, anchor="ctr",
            )
            bullets = column.get("bullets") or []
            if not isinstance(bullets, list):
                raise ValueError(f"slide {index + 1}: column bullets must be a list")
            bullet_text = "\n".join(str(item) for item in bullets)
            if bullet_text:
                shape_id = add_text(
                    tree, shape_id, f"Column {col_index + 1} Bullets", bullet_text,
                    x + emu(0.35), emu(3.0), col_w - emu(0.7), height - emu(4.2), 16,
                    text_color, body, bullets=True, anchor="t",
                )
    elif layout == "timeline":
        shape_id = add_text(
            tree, shape_id, "Title", title,
            margin, emu(0.6), width - emu(2.0), emu(0.8), 36, text_color, heading,
            bold=True, anchor="ctr",
        )
        steps = spec.get("steps") or []
        if not isinstance(steps, list) or not 2 <= len(steps) <= 5:
            raise ValueError(f"slide {index + 1}: timeline needs 2 to 5 steps")
        usable = width - margin * 2
        step_w = usable // len(steps)
        for step_index, step in enumerate(steps):
            if not isinstance(step, dict):
                raise ValueError(f"slide {index + 1}: each step must be an object")
            cx = margin + step_index * step_w + step_w // 2
            label = str(step.get("label") or f"Step {step_index + 1}")
            detail = str(step.get("detail") or "")
            circle_d = emu(0.75)
            shape_frame(
                tree, shape_id, f"Step {step_index + 1} Circle",
                cx - circle_d // 2, emu(2.0), circle_d, circle_d,
                theme["accent2"] if step_index == len(steps) - 1 else theme["accent"], "ellipse",
            )
            shape_id += 1
            shape_id = add_text(
                tree, shape_id, f"Step {step_index + 1} Label", label,
                cx - step_w // 2 + emu(0.1), emu(3.0), step_w - emu(0.2), emu(0.5), 18,
                text_color, heading, bold=True, anchor="ctr",
            )
            if detail:
                shape_id = add_text(
                    tree, shape_id, f"Step {step_index + 1} Detail", detail,
                    cx - step_w // 2 + emu(0.1), emu(3.6), step_w - emu(0.2), emu(1.4), 14,
                    theme["muted"] if not dark else text_color, body, anchor="t",
                )
    else:  # content
        subtitle = str(spec.get("subtitle") or "")
        shape_id = add_text(
            tree, shape_id, "Kicker", subtitle.upper() if subtitle else "OVERVIEW",
            margin, emu(0.55), width - emu(2.0), emu(0.35), 11, theme["accent2"], body,
            bold=True, anchor="t",
        )
        shape_id = add_text(
            tree, shape_id, "Title", title,
            margin, emu(1.0), width - emu(2.2), emu(0.9), 34, text_color, heading,
            bold=True, anchor="ctr",
        )
        bullets = spec.get("bullets") or []
        cards = spec.get("cards") or []
        if not isinstance(bullets, list):
            raise ValueError(f"slide {index + 1}: bullets must be a list")
        if not isinstance(cards, list):
            raise ValueError(f"slide {index + 1}: cards must be a list")
        if cards:
            if len(cards) > 3:
                raise ValueError(f"slide {index + 1}: at most 3 cards are supported")
            card_gap = emu(0.3)
            card_w = (width - margin * 2 - card_gap * (len(cards) - 1)) // len(cards)
            for card_index, card in enumerate(cards):
                if not isinstance(card, dict):
                    raise ValueError(f"slide {index + 1}: each card must be an object")
                x = margin + card_index * (card_w + card_gap)
                shape_frame(
                    tree, shape_id, f"Card {card_index + 1}",
                    x, emu(2.2), card_w, emu(3.6), theme["surface"], "roundRect",
                )
                shape_id += 1
                card_title = str(card.get("title") or f"Card {card_index + 1}")
                shape_id = add_text(
                    tree, shape_id, f"Card {card_index + 1} Title", card_title,
                    x + emu(0.3), emu(2.5), card_w - emu(0.6), emu(0.7), 20,
                    theme["accent"], heading, bold=True, anchor="ctr",
                )
                card_text = str(card.get("text") or "")
                if card_text:
                    shape_id = add_text(
                        tree, shape_id, f"Card {card_index + 1} Text", card_text,
                        x + emu(0.3), emu(3.4), card_w - emu(0.6), emu(2.0), 15,
                        text_color, body, anchor="t",
                    )
        elif bullets:
            bullet_text = "\n".join(str(item) for item in bullets)
            shape_id = add_text(
                tree, shape_id, "Bullets", bullet_text,
                margin, emu(2.3), width - emu(3.4), height - emu(3.7), 20,
                text_color, body, bullets=True, anchor="t",
            )
        else:
            shape_id = add_text(
                tree, shape_id, "Body", "Add a message, bullets, or cards in the deck spec.",
                margin, emu(2.5), width - emu(3.4), emu(1.2), 18, theme["muted"], body,
                anchor="t",
            )

    clr_map_ovr = ET.SubElement(root, qn(P_NS, "clrMapOvr"))
    ET.SubElement(clr_map_ovr, qn(A_NS, "masterClrMapping"))
    return xml_bytes(root), note


def build_content_types(slide_count: int, notes_count: int) -> bytes:
    ns = "http://schemas.openxmlformats.org/package/2006/content-types"
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        f'<Types xmlns="{ns}">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
    ]
    for index in range(1, slide_count + 1):
        lines.append(
            f'<Override PartName="/ppt/slides/slide{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
    for index in range(1, notes_count + 1):
        lines.append(
            f'<Override PartName="/ppt/notesSlides/notesSlide{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
        )
    lines.append("</Types>")
    return ("\n".join(lines)).encode("utf-8")


def build_core_props(title: str) -> bytes:
    safe = html.escape(title)
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>{safe}</dc:title>
  <dc:creator>Lineeks</dc:creator>
  <cp:lastModifiedBy>Lineeks</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">2026-01-01T00:00:00Z</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">2026-01-01T00:00:00Z</dcterms:modified>
</cp:coreProperties>
'''.encode("utf-8")


def build_app_props(slide_count: int) -> bytes:
    vt = "http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"
    ext = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
    root = ET.Element(qn(ext, "Properties"))
    ET.SubElement(root, qn(ext, "Application")).text = "Lineeks PPTX"
    ET.SubElement(root, qn(ext, "AppVersion")).text = "1.0000"
    slides = ET.SubElement(root, qn(ext, "Slides"))
    slides.text = str(slide_count)
    titles = ET.SubElement(root, qn(ext, "TitlesOfParts"))
    vector = ET.SubElement(titles, qn(vt, "vector"), size=str(slide_count), baseType="lpstr")
    for index in range(slide_count):
        ET.SubElement(vector, qn(vt, "lpstr")).text = f"Slide {index + 1}"
    return xml_bytes(root)


def create_deck(spec: dict[str, object], config: dict[str, object], output: Path) -> None:
    if not isinstance(spec, dict):
        raise ValueError("spec must be a JSON object")
    slides = spec.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("spec.slides must be a non-empty list")
    width = int(config["slide_width_emu"])
    height = int(config["slide_height_emu"])
    if width <= 0 or height <= 0:
        raise ValueError("slide dimensions must be positive")
    theme = resolve_theme(spec, config)

    presentation_rels = [
        ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster", "slideMasters/slideMaster1.xml", False),
        ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster", "notesMasters/notesMaster1.xml", False),
    ]
    for index in range(len(slides)):
        presentation_rels.append((
            f"rId{index + 3}",
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
            f"slides/slide{index + 1}.xml",
            False,
        ))

    parts: dict[str, bytes] = {
        "[Content_Types].xml": build_content_types(len(slides), 0),
        "_rels/.rels": rels_bytes([
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument", "ppt/presentation.xml", False),
            ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "docProps/core.xml", False),
            ("rId3", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties", "docProps/app.xml", False),
        ]),
        "docProps/core.xml": build_core_props(str(spec.get("title") or "Presentation")),
        "docProps/app.xml": build_app_props(len(slides)),
        "ppt/presentation.xml": build_presentation_xml(width, height, len(slides)),
        "ppt/_rels/presentation.xml.rels": rels_bytes(presentation_rels),
        "ppt/theme/theme1.xml": build_theme_xml(theme),
        "ppt/slideMasters/slideMaster1.xml": build_slide_master_xml(theme),
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": rels_bytes([
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout", "../slideLayouts/slideLayout1.xml", False),
            ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme", "../theme/theme1.xml", False),
        ]),
        "ppt/slideLayouts/slideLayout1.xml": build_slide_layout_xml(theme),
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": rels_bytes([
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster", "../slideMasters/slideMaster1.xml", False),
        ]),
        "ppt/notesMasters/notesMaster1.xml": build_notes_master_xml(),
        "ppt/notesMasters/_rels/notesMaster1.xml.rels": rels_bytes([
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme", "../theme/theme1.xml", False),
        ]),
    }

    notes_parts: dict[str, bytes] = {}
    notes_count = 0
    for index, slide_spec in enumerate(slides):
        if not isinstance(slide_spec, dict):
            raise ValueError(f"slide {index + 1} must be an object")
        slide_xml, note = build_slide(slide_spec, theme, width, height, index)
        slide_no = index + 1
        parts[f"ppt/slides/slide{slide_no}.xml"] = slide_xml
        slide_rels = [
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout", "../slideLayouts/slideLayout1.xml", False),
        ]
        if note:
            notes_count += 1
            slide_rels.append((
                "rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide",
                f"../notesSlides/notesSlide{notes_count}.xml", False,
            ))
            notes_parts[f"ppt/notesSlides/notesSlide{notes_count}.xml"] = xml_bytes(add_note(ET.fromstring(slide_xml), note))
            notes_parts[f"ppt/notesSlides/_rels/notesSlide{notes_count}.rels"] = rels_bytes([
                ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide", f"../slides/slide{slide_no}.xml", False),
                ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster", "../notesMasters/notesMaster1.xml", False),
            ])
        parts[f"ppt/slides/_rels/slide{slide_no}.xml.rels"] = rels_bytes(slide_rels)

    parts.update(notes_parts)
    parts["[Content_Types].xml"] = build_content_types(len(slides), notes_count)

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(parts):
            archive.writestr(name, parts[name])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True, help="UTF-8 JSON deck spec")
    parser.add_argument("--output", type=Path, required=True, help="Output .pptx path")
    parser.add_argument("--config", type=Path, help="Optional JSON config override")
    args = parser.parse_args()

    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        config = load_config(args.config)
        create_deck(spec, config, args.output)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"spec error: {exc}", file=sys.stderr)
        return 2
    print(f"created={args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
