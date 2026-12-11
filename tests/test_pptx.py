import importlib.util
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "lineeks-pptx"
    / "scripts"
    / "create_deck.py"
)

spec = importlib.util.spec_from_file_location("create_deck", SCRIPT)
create_deck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(create_deck)

VALIDATE_SCRIPT = SCRIPT.with_name("validate_pptx.py")
validate_spec = importlib.util.spec_from_file_location("validate_pptx", VALIDATE_SCRIPT)
validate_pptx = importlib.util.module_from_spec(validate_spec)
validate_spec.loader.exec_module(validate_pptx)


def test_normalize_hex_rejects_invalid_colors():
    assert create_deck.normalize_hex("#1f5e70", "color") == "1F5E70"
    with pytest.raises(ValueError, match="6-digit hex"):
        create_deck.normalize_hex("12345", "color")


def test_contrast_ratio_handles_black_and_white():
    assert validate_pptx.contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(21)
    assert validate_pptx.contrast_ratio((255, 255, 255), (255, 255, 255)) == pytest.approx(1)


def test_build_slide_rejects_unknown_layout():
    with pytest.raises(ValueError, match="unknown layout"):
        create_deck.build_slide({"layout": "poster"}, {}, 12192000, 6858000, 0)


def test_build_slide_rejects_comparison_without_two_columns():
    with pytest.raises(ValueError, match="exactly 2 columns"):
        create_deck.build_slide(
            {"layout": "comparison", "title": "Compare", "columns": []},
            create_deck.DEFAULT_THEME,
            12192000,
            6858000,
            0,
        )


def test_create_deck_writes_readable_package(tmp_path):
    deck_spec = {
        "title": "Smoke Deck",
        "slides": [
            {
                "layout": "title",
                "title": "Smoke Deck",
                "subtitle": "QA",
                "note": "Opening note.",
            },
            {
                "layout": "content",
                "title": "Three shifts",
                "cards": [
                    {"title": "Tokens", "text": "One source for color and type."},
                    {"title": "Layouts", "text": "Fewer frames, clearer intent."},
                ],
            },
            {
                "layout": "timeline",
                "title": "Next steps",
                "steps": [
                    {"label": "Audit", "detail": "Inventory screens."},
                    {"label": "Pilot", "detail": "Apply tokens."},
                ],
            },
        ],
    }
    spec_path = tmp_path / "spec.json"
    spec_path.write_text(__import__("json").dumps(deck_spec), encoding="utf-8")
    output = tmp_path / "deck.pptx"

    create_deck.create_deck(deck_spec, create_deck.DEFAULT_CONFIG, output)

    errors, _ = validate_pptx.validate(output, validate_pptx.DEFAULT_CONFIG)
    assert errors == []
    assert output.stat().st_size > 0
