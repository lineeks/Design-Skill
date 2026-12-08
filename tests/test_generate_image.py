import importlib.util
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
