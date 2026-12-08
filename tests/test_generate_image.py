import importlib.util
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "common"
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
