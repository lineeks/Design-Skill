import importlib.util
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "lineeks-canvas-design"
    / "scripts"
    / "create_canvas.py"
)
spec = importlib.util.spec_from_file_location("create_canvas", SCRIPT)
create_canvas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(create_canvas)

BASE_SPEC = {
    "title": "Quiet Signal",
    "labels": ["STUDY 01", "FIELD NOTES"],
    "motif": "field",
    "seed": 7,
    "size": {"width": 1200, "height": 1600},
    "margin": 120,
    "palette": {
        "bg": "F4F1EA",
        "ink": "17242E",
        "accent": "B85042",
        "soft": "D6D9D3",
    },
    "density": 28,
    "focus": "center",
}


def test_validate_spec_normalizes_colors():
    normalized = create_canvas.validate_spec(BASE_SPEC)
    assert normalized["palette"]["bg"] == "F4F1EA"
    assert normalized["density"] == 28


def test_validate_spec_rejects_unknown_motif():
    data = dict(BASE_SPEC, motif="noise")
    with pytest.raises(ValueError, match="unknown motif"):
        create_canvas.validate_spec(data)


def test_svg_is_deterministic_and_self_contained():
    spec = create_canvas.validate_spec(BASE_SPEC)
    one = create_canvas.build_svg(spec)
    two = create_canvas.build_svg(spec)
    assert one == two
    assert '<svg xmlns="http://www.w3.org/2000/svg"' in one
    assert "http://" not in one.replace("http://www.w3.org/2000/svg", "")
    assert "Quiet Signal" in one


def test_escape_title_prevents_markup_injection():
    data = dict(BASE_SPEC, title="A < B")
    svg = create_canvas.build_svg(create_canvas.validate_spec(data))
    assert "A &lt; B" in svg
