import importlib.util
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "lineeks-theme-factory"
    / "scripts"
    / "theme_cli.py"
)
spec = importlib.util.spec_from_file_location("theme_cli", SCRIPT)
theme_cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme_cli)


def test_all_bundled_themes_validate():
    config = theme_cli.DEFAULT_CONFIG
    for path in theme_cli.theme_paths():
        errors = theme_cli.validate_theme(theme_cli.load_theme(path), config)
        assert errors == [], f"{path.name}: {errors}"


def test_contrast_ratio_black_white():
    assert theme_cli.contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(21)


def test_validate_theme_rejects_low_contrast():
    data = {
        "name": "Bad",
        "description": "Low contrast test",
        "colors": {
            "bg": "FFFFFF",
            "surface": "FFFFFF",
            "text": "EEEEEE",
            "muted": "777777",
            "accent": "000000",
            "accent2": "333333",
            "inverse": "FFFFFF",
        },
        "fonts": {"heading": "Arial", "body": "Arial"},
    }
    errors = theme_cli.validate_theme(data, theme_cli.DEFAULT_CONFIG)
    assert any("contrast text on bg" in error for error in errors)


def test_export_formats(tmp_path):
    path = theme_cli.theme_paths()[0]
    data = theme_cli.load_theme(path)
    css_path = tmp_path / "tokens.css"
    css_path.write_text(theme_cli.theme_css(data), encoding="utf-8")
    assert "--color-bg:" in css_path.read_text(encoding="utf-8")
    tokens = theme_cli.theme_tokens(data)
    assert tokens["colors"]["bg"].startswith("#")


def test_preview_is_self_contained(tmp_path):
    themes = [theme_cli.load_theme(path) for path in theme_cli.theme_paths()]
    html = theme_cli.build_preview(themes)
    assert "<!doctype html>" in html
    assert "Lineeks theme showcase" in html
    assert len(themes) == 10
