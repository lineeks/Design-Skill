import importlib.util
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "lineeks-pdf"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
COMMON = SCRIPTS / "pdf_common.py"
CREATE = SCRIPTS / "create_pdf.py"
VALIDATE = SCRIPTS / "validate_pdf.py"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("pdf_common", COMMON)
create = load("create_pdf", CREATE)
validate = load("validate_pdf", VALIDATE)


def test_pdf_escape_rejects_non_latin_text():
    assert common.pdf_escape("A (B)") == "A \\(B\\)"
    with pytest.raises(ValueError, match="unsupported character"):
        common.pdf_escape("中文")


def test_create_pdf_writes_valid_structure(tmp_path):
    spec = {
        "title": "Cover",
        "pages": [
            {
                "size": "A4",
                "background": "F7FAFC",
                "items": [
                    {"type": "rect", "x": 10, "y": 700, "w": 100, "h": 6, "fill": "1F5E70"},
                    {
                        "type": "text",
                        "text": "Portfolio 2026",
                        "x": 56,
                        "y": 650,
                        "size": 28,
                        "font": "Helvetica-Bold",
                        "color": "102A43",
                    },
                    {"type": "ellipse", "x": 200, "y": 200, "w": 80, "h": 40, "fill": "E8F0F4"},
                    {"type": "line", "x1": 56, "y1": 590, "x2": 539, "y2": 590, "color": "D6E2EA"},
                ],
            }
        ],
    }
    output = tmp_path / "cover.pdf"
    output.write_bytes(create.build_pdf(spec))

    errors, warnings = validate.validate(output, validate.DEFAULT_CONFIG)
    assert errors == []
    assert warnings == []
    assert output.read_bytes().startswith(b"%PDF-1.4")
    assert output.read_bytes().rstrip().endswith(b"%%EOF")


def test_validate_flags_truncated_pdf(tmp_path):
    output = tmp_path / "broken.pdf"
    output.write_bytes(b"%PDF-1.4\n1 0 obj\n<< >>\nendobj\n")
    errors, _ = validate.validate(output, validate.DEFAULT_CONFIG)
    assert any("EOF" in error for error in errors)


def test_unknown_page_size_fails():
    with pytest.raises(ValueError, match="unknown page size"):
        create.resolve_page_size("POSTER")
