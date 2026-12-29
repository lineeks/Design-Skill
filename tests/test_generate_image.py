import base64
import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "lineeks-gpt-image-2"
    / "scripts"
    / "generate_image.py"
)

spec = importlib.util.spec_from_file_location("generate_image", SCRIPT)
generate_image = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate_image)


def test_trusted_auth_download_host_accepts_same_root_domain():
    assert generate_image.trusted_auth_download_host(
        "https://cdn.example.com/a.png", "https://api.example.com/v1"
    )
    assert generate_image.trusted_auth_download_host(
        "https://api.example.com/a.png", "https://api.example.com/v1"
    )
    assert not generate_image.trusted_auth_download_host(
        "https://evil.example.net/a.png", "https://api.example.com/v1"
    )
    assert not generate_image.trusted_auth_download_host(
        "https://cdn.example.com/a.png", ""
    )


def test_should_retry_download_with_auth_requires_401_https_and_marker():
    url = "https://cdn.example.com/a.png"
    assert generate_image.should_retry_download_with_auth(401, "Missing API key", url)
    assert generate_image.should_retry_download_with_auth(401, "invalid token", url)
    assert not generate_image.should_retry_download_with_auth(403, "Missing API key", url)
    assert not generate_image.should_retry_download_with_auth(
        401, "Missing API key", "http://cdn.example.com/a.png"
    )


def test_retry_delay_seconds_is_bounded():
    assert generate_image.retry_delay_seconds("3", 5) == 3
    assert generate_image.retry_delay_seconds("999", 5) == 60
    assert generate_image.retry_delay_seconds("0", 5) == 1
    assert generate_image.retry_delay_seconds("not-a-number", 5) == 5


def test_official_openai_defaults():
    assert generate_image.DEFAULT_BASE_URL == "https://api.openai.com/v1"
    assert generate_image.DEFAULT_MODEL == "gpt-image-2"
    assert generate_image.DEFAULT_RESPONSE_FORMAT == ""


def test_load_config_uses_official_base_url(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    config_path = tmp_path / "config.json"
    config_path.write_text('{"api_key": "test-key"}', encoding="utf-8")

    config = generate_image.load_config(config_path)

    assert config["api_key"] == "test-key"
    assert config["base_url"] == "https://api.openai.com/v1"


def test_load_config_falls_back_to_openai_api_key(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "env-key")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    config_path = tmp_path / "config.json"
    config_path.write_text('{"api_key": "YOUR_API_KEY"}', encoding="utf-8")

    assert generate_image.load_config(config_path)["api_key"] == "env-key"


def test_load_config_requires_a_key(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    config_path = tmp_path / "config.json"
    config_path.write_text('{"api_key": ""}', encoding="utf-8")

    with pytest.raises(RuntimeError, match="Missing API key"):
        generate_image.load_config(config_path)


def test_http_error_mentions_openai():
    message = generate_image.format_http_error(401, '{"error": {"message": "bad key"}}')
    assert "OpenAI authentication failed" in message
    assert "bad key" in message


class FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    def read(self) -> bytes:
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class FakeOpener:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload
        self.requests = []

    def open(self, request, timeout=None):
        self.requests.append(request)
        return FakeResponse(self.payload)


def test_encode_multipart_contains_fields_and_file(tmp_path):
    image = tmp_path / "ref.png"
    image.write_bytes(b"PNGDATA")

    body, content_type = generate_image.encode_multipart(
        {"model": "gpt-image-2", "prompt": "edit"}, [("image", image)]
    )
    boundary = content_type.split("boundary=", 1)[1]

    assert content_type.startswith("multipart/form-data; boundary=")
    assert b'name="model"\r\n\r\ngpt-image-2' in body
    assert b'name="prompt"\r\n\r\nedit' in body
    assert b'name="image"; filename="ref.png"' in body
    assert b"Content-Type: image/png" in body
    assert b"PNGDATA" in body
    assert body.endswith(f"--{boundary}--\r\n".encode())


def test_post_multipart_sends_multipart_request(tmp_path):
    image = tmp_path / "ref.jpg"
    image.write_bytes(b"JPG")
    opener = FakeOpener(b'{"data":[{"b64_json":"aGk="}]}')

    result = generate_image.post_multipart(
        "https://api.openai.com/v1/images/edits",
        "test-key",
        {"model": "gpt-image-2"},
        [("image", image)],
        opener,
    )

    assert result["data"][0]["b64_json"] == "aGk="
    request = opener.requests[0]
    assert request.get_method() == "POST"
    assert request.full_url == "https://api.openai.com/v1/images/edits"
    assert request.get_header("Authorization") == "Bearer test-key"
    assert request.get_header("Content-type").startswith("multipart/form-data; boundary=")
    assert b"Content-Type: image/jpeg" in request.data


def test_generate_image_bytes_routes_between_generations_and_edits(tmp_path, monkeypatch):
    config = {"api_key": "test-key", "base_url": "https://api.example.com/v1", "model": "gpt-image-2"}
    calls = []
    encoded = base64.b64encode(b"img").decode()

    def fake_post_json(url, api_key, payload, opener):
        calls.append(("json", url, payload, None))
        return {"data": [{"b64_json": encoded}]}

    def fake_post_multipart(url, api_key, fields, files, opener):
        calls.append(("multipart", url, fields, files))
        return {"data": [{"b64_json": encoded}]}

    monkeypatch.setattr(generate_image, "post_json", fake_post_json)
    monkeypatch.setattr(generate_image, "post_multipart", fake_post_multipart)

    ref = tmp_path / "ref.png"
    ref.write_bytes(b"x")
    mask = tmp_path / "mask.png"
    mask.write_bytes(b"y")

    assert generate_image.generate_image_bytes(config, None, "prompt", "1024x1024") == b"img"
    assert calls[-1][0] == "json"
    assert calls[-1][1] == "https://api.example.com/v1/images/generations"

    assert generate_image.generate_image_bytes(config, None, "prompt", "1024x1024", [ref], mask) == b"img"
    assert calls[-1][0] == "multipart"
    assert calls[-1][1] == "https://api.example.com/v1/images/edits"
    assert calls[-1][3] == [("image", ref), ("mask", mask)]


def test_multiple_reference_images_use_image_array_field(tmp_path, monkeypatch):
    config = {"api_key": "test-key", "base_url": "https://api.example.com/v1", "model": "gpt-image-2"}
    captured = {}

    def fake_post_multipart(url, api_key, fields, files, opener):
        captured["files"] = files
        return {"data": [{"b64_json": base64.b64encode(b"img").decode()}]}

    monkeypatch.setattr(generate_image, "post_multipart", fake_post_multipart)
    refs = []
    for name in ("a.png", "b.png"):
        path = tmp_path / name
        path.write_bytes(b"x")
        refs.append(path)

    generate_image.generate_image_bytes(config, None, "prompt", "1024x1024", refs)

    assert captured["files"] == [("image[]", refs[0]), ("image[]", refs[1])]


def test_main_rejects_mask_without_image(tmp_path, monkeypatch, capsys):
    config = tmp_path / "config.json"
    config.write_text('{"api_key": "test-key"}', encoding="utf-8")
    prompt = tmp_path / "prompt.txt"
    prompt.write_text("edit", encoding="utf-8")
    mask = tmp_path / "mask.png"
    mask.write_bytes(b"x")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_image.py",
            "--config",
            str(config),
            "--prompt-file",
            str(prompt),
            "--mask",
            str(mask),
            "--output",
            str(tmp_path / "out.png"),
        ],
    )

    assert generate_image.main() == 2
    assert "--mask requires at least one --image" in capsys.readouterr().err


def test_main_rejects_missing_reference_image(tmp_path, monkeypatch, capsys):
    config = tmp_path / "config.json"
    config.write_text('{"api_key": "test-key"}', encoding="utf-8")
    prompt = tmp_path / "prompt.txt"
    prompt.write_text("edit", encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_image.py",
            "--config",
            str(config),
            "--prompt-file",
            str(prompt),
            "--image",
            str(tmp_path / "missing.png"),
            "--output",
            str(tmp_path / "out.png"),
        ],
    )

    assert generate_image.main() == 2
    assert "Input image not found" in capsys.readouterr().err
