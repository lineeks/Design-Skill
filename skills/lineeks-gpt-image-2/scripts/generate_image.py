#!/usr/bin/env python3
"""Generate a PNG image through the official OpenAI Images API."""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path


DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-image-2"
DEFAULT_SIZE = "1024x1024"
DEFAULT_RESPONSE_FORMAT = ""
PLACEHOLDER_API_KEY = "YOUR_API_KEY"
DEFAULT_CONFIG = {
    "base_url": DEFAULT_BASE_URL,
    "api_key": PLACEHOLDER_API_KEY,
    "model": DEFAULT_MODEL,
    "default_size": DEFAULT_SIZE,
    "response_format": DEFAULT_RESPONSE_FORMAT,
    "force_ipv4": True,
    "use_system_proxy": True,
    "fallback_to_direct": True,
    "proxy": "",
}
SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = SKILL_ROOT / "config.json"
ORIGINAL_GETADDRINFO = socket.getaddrinfo
USER_AGENT = "LineeksDesignSkill/1.0"
GENERATION_RETRY_DELAYS = (5, 15)


class HTTPStatusError(RuntimeError):
    """An upstream HTTP error that preserves the status for retry decisions."""

    def __init__(self, status_code: int, body: str, retry_after: str = "") -> None:
        self.status_code = status_code
        self.body = body
        self.retry_after = retry_after
        super().__init__(format_http_error(status_code, body))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate an image through the official OpenAI Images API.")
    parser.add_argument("--prompt", help="Image prompt. On Windows prefer --prompt-file for non-ASCII text.")
    parser.add_argument("--prompt-file", help="Path to a UTF-8 text file holding the prompt. Takes precedence over --prompt.")
    parser.add_argument("--output", help="PNG output path.")
    parser.add_argument(
        "--image",
        action="append",
        default=[],
        metavar="PATH",
        help="Reference image to edit. Repeat to pass multiple images; this switches to the images/edits endpoint.",
    )
    parser.add_argument("--mask", metavar="PATH", help="Optional mask image for edits; requires at least one --image.")
    parser.add_argument("--size", help=f"Image size. Defaults to config default_size or {DEFAULT_SIZE}.")
    parser.add_argument("--response-format", help="Optional response format; leave empty for official GPT Image models.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to config.json.")
    parser.add_argument("--diagnose", action="store_true", help="Run network/config diagnostics without generating.")
    parser.add_argument("--use-system-proxy", action="store_true", help="Use OS/env proxy settings for this run.")
    parser.add_argument("--no-system-proxy", action="store_true", help="Force a direct connection for this run.")
    parser.add_argument("--no-direct-fallback", action="store_true", help="Do not retry direct if the proxy path fails.")
    parser.add_argument("--no-force-ipv4", action="store_true", help="Allow IPv6 DNS results for this run.")
    return parser.parse_args()


def write_demo_config(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_config(path: Path) -> dict:
    if not path.exists():
        write_demo_config(path)
        if not os.environ.get("OPENAI_API_KEY", "").strip():
            raise RuntimeError(
                f"Created a config template at {path}. Set api_key or OPENAI_API_KEY and run again."
            )

    try:
        config = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in config file {path}: {exc}") from exc

    if not isinstance(config, dict):
        raise RuntimeError(f"Config file {path} must contain a JSON object.")

    config = dict(config)

    api_key = str(config.get("api_key", "")).strip()
    if not api_key or api_key == PLACEHOLDER_API_KEY:
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            f"Missing API key. Set api_key in {path} or export OPENAI_API_KEY."
        )
    config["api_key"] = api_key

    base_url = str(config.get("base_url", "")).strip()
    if not base_url:
        base_url = os.environ.get("OPENAI_BASE_URL", "").strip()
    config["base_url"] = (base_url or DEFAULT_BASE_URL).rstrip("/")

    return config


def config_bool(config: dict, key: str, default: bool) -> bool:
    value = config.get(key, default)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return bool(value)


def force_ipv4_dns() -> None:
    def getaddrinfo_ipv4(host, port, family=0, type=0, proto=0, flags=0):
        results = ORIGINAL_GETADDRINFO(host, port, family, type, proto, flags)
        ipv4_results = [item for item in results if item[0] == socket.AF_INET]
        return ipv4_results or results

    socket.getaddrinfo = getaddrinfo_ipv4


def build_opener(config: dict, use_system_proxy: bool) -> urllib.request.OpenerDirector:
    proxy = str(config.get("proxy", "")).strip()
    if proxy:
        proxy_handler = urllib.request.ProxyHandler({"http": proxy, "https": proxy})
    elif use_system_proxy:
        proxy_handler = urllib.request.ProxyHandler()
    else:
        proxy_handler = urllib.request.ProxyHandler({})

    return urllib.request.build_opener(proxy_handler)


def effective_use_system_proxy(config: dict, args: argparse.Namespace) -> bool:
    if getattr(args, "no_system_proxy", False):
        return False
    return bool(getattr(args, "use_system_proxy", False)) or config_bool(config, "use_system_proxy", True)


def proxy_mode(config: dict, use_system_proxy: bool) -> str:
    proxy = str(config.get("proxy", "")).strip()
    if proxy:
        return "explicit proxy from config"
    if use_system_proxy:
        return "system/env proxy"
    return "direct connection, system proxy disabled"


def uses_proxy_path(config: dict, use_system_proxy: bool) -> bool:
    return bool(str(config.get("proxy", "")).strip() or use_system_proxy)


def direct_config(config: dict) -> dict:
    direct = dict(config)
    direct["proxy"] = ""
    direct["use_system_proxy"] = False
    return direct


def should_fallback_to_direct(config: dict, args: argparse.Namespace, use_system_proxy: bool) -> bool:
    if getattr(args, "no_direct_fallback", False):
        return False
    return uses_proxy_path(config, use_system_proxy) and config_bool(config, "fallback_to_direct", True)


def post_json(url: str, api_key: str, payload: dict, opener: urllib.request.OpenerDirector) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with opener.open(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise HTTPStatusError(exc.code, body, exc.headers.get("Retry-After", "")) from exc


def guess_image_type(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    return mime or "application/octet-stream"


def encode_multipart(fields: dict[str, str], files: list[tuple[str, Path]]) -> tuple[bytes, str]:
    """Encode text fields and image files as multipart/form-data with the stdlib only."""
    boundary = f"----LineeksDesignBoundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for name, value in fields.items():
        chunks.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8")
        )
        chunks.append(str(value).encode("utf-8"))
        chunks.append(b"\r\n")
    for field_name, path in files:
        filename = path.name.replace('"', "_").replace("\r", "").replace("\n", "")
        chunks.append(
            (
                f'--{boundary}\r\nContent-Disposition: form-data; name="{field_name}"; '
                f'filename="{filename}"\r\nContent-Type: {guess_image_type(path)}\r\n\r\n'
            ).encode("utf-8")
        )
        chunks.append(path.read_bytes())
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def post_multipart(
    url: str,
    api_key: str,
    fields: dict[str, str],
    files: list[tuple[str, Path]],
    opener: urllib.request.OpenerDirector,
) -> dict:
    body, content_type = encode_multipart(fields, files)
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with opener.open(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise HTTPStatusError(exc.code, error_body, exc.headers.get("Retry-After", "")) from exc


def format_http_error(status_code: int, body: str) -> str:
    message = ""
    try:
        parsed = json.loads(body)
        error = parsed.get("error")
        if isinstance(error, dict):
            message = str(error.get("message", "")).strip()
    except json.JSONDecodeError:
        pass

    detail = message or body

    if status_code == 401:
        return f"OpenAI authentication failed. Check OPENAI_API_KEY or api_key in config.json. HTTP 401: {detail}"
    if status_code == 403:
        return f"OpenAI denied access to the requested model. Check your account permissions. HTTP 403: {detail}"
    if status_code == 404:
        return (
            "OpenAI endpoint or model not found. Check base_url and the model name in config.json. "
            f"HTTP 404: {detail}"
        )
    if status_code == 429:
        return f"OpenAI rate limit or quota exceeded. Retry later or check your plan. HTTP 429: {detail}"

    return f"HTTP {status_code} from the OpenAI Images API: {detail}"


def format_url_error(exc: urllib.error.URLError) -> str:
    text = str(exc)
    if "10061" in text or "ConnectionRefusedError" in text or "actively refused" in text or "refused" in text:
        return (
            "Network connection to the OpenAI API was refused. On Windows this is commonly caused by a stale local proxy. "
            "This script uses the system proxy by default and can retry direct when fallback_to_direct is true. "
            "Check config proxy/use_system_proxy if this repeats. "
            f"Original error: {text}"
        )
    return text


def trusted_auth_download_host(url: str, base_url: str) -> bool:
    url_host = (urllib.parse.urlparse(url).hostname or "").lower()
    base_host = (urllib.parse.urlparse(base_url).hostname or "").lower()
    if not url_host:
        return False
    if base_host and url_host == base_host:
        return True
    if not base_host or "." not in base_host:
        return False
    root_domain = ".".join(base_host.split(".")[-2:])
    return url_host.endswith("." + root_domain)


def build_download_request(url: str, headers: dict) -> urllib.request.Request:
    return urllib.request.Request(url, headers=headers)


def should_retry_download_with_auth(status_code: int, body: str, url: str) -> bool:
    if status_code != 401:
        return False
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() != "https":
        return False
    marker = body.lower()
    return "missing api key" in marker or "authorization" in marker or "invalid token" in marker


def open_download_request(
    url: str,
    opener: urllib.request.OpenerDirector,
    headers: dict,
) -> bytes:
    request = build_download_request(url, headers)
    with opener.open(request, timeout=120) as response:
        return response.read()


def direct_download_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def try_download_with_retries(
    url: str,
    opener: urllib.request.OpenerDirector,
    headers: dict,
    label: str,
) -> tuple[bytes | None, str]:
    last_error = ""
    retry_delays = [0, 5, 15, 30, 60]
    for attempt, delay in enumerate(retry_delays, start=1):
        if delay:
            time.sleep(delay)
        try:
            return open_download_request(url, opener, headers), ""
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            last_error = f"{label} HTTP {exc.code}: {body or exc.reason}"
            if not should_retry_download_with_auth(exc.code, body, url):
                raise RuntimeError(f"Image URL download failed. {last_error}") from exc
            if attempt == len(retry_delays):
                break
        except (urllib.error.URLError, TimeoutError, socket.timeout) as exc:
            last_error = f"{label} network error: {format_url_error(exc)}"
            break
    return None, last_error


def download_url(url: str, opener: urllib.request.OpenerDirector, api_key: str, base_url: str) -> bytes:
    send_auth = trusted_auth_download_host(url, base_url)
    headers = {
        "Accept": "application/octet-stream,image/*,*/*",
        "User-Agent": USER_AGENT,
    }
    if send_auth:
        headers["Authorization"] = f"Bearer {api_key}"

    if send_auth:
        image_bytes, last_error = try_download_with_retries(url, opener, headers, "primary-auth")
        if image_bytes is not None:
            return image_bytes
        raise RuntimeError(f"Image URL download failed after retries. {last_error}")

    last_error = ""
    for label, candidate_opener in (
        ("direct-image-url", direct_download_opener()),
        ("primary-image-url", opener),
    ):
        image_bytes, last_error = try_download_with_retries(url, candidate_opener, headers, label)
        if image_bytes is not None:
            return image_bytes

    if not send_auth and should_retry_download_with_auth(401, last_error, url):
        retry_headers = dict(headers)
        retry_headers["Authorization"] = f"Bearer {api_key}"
        try:
            return open_download_request(url, opener, retry_headers)
        except urllib.error.HTTPError as retry_exc:
            retry_body = retry_exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Image URL download failed after public-download retries and Authorization retry. "
                f"HTTP {retry_exc.code}: {retry_body or retry_exc.reason}"
            ) from retry_exc

    raise RuntimeError(f"Image URL download failed after retries. {last_error}")


def extract_image_bytes(response: dict, opener: urllib.request.OpenerDirector, api_key: str, base_url: str) -> bytes:
    data = response.get("data")
    if not isinstance(data, list) or not data:
        raise RuntimeError(f"Unexpected response: {json.dumps(response, ensure_ascii=False)[:1000]}")

    first = data[0]
    if not isinstance(first, dict):
        raise RuntimeError(f"Unexpected image item: {first!r}")

    b64_json = first.get("b64_json")
    if b64_json:
        return base64.b64decode(b64_json)

    image_url = first.get("url")
    if image_url:
        return download_url(image_url, opener, api_key, base_url)

    raise RuntimeError(f"No b64_json or url in response item: {json.dumps(first, ensure_ascii=False)}")


def probe_get(url: str, opener: urllib.request.OpenerDirector, headers: dict | None = None) -> tuple[int | None, str]:
    request = urllib.request.Request(url, headers=headers or {"Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with opener.open(request, timeout=30) as response:
            body = response.read(500).decode("utf-8", errors="replace")
            return response.status, body
    except urllib.error.HTTPError as exc:
        body = exc.read(500).decode("utf-8", errors="replace")
        return exc.code, body
    except urllib.error.URLError as exc:
        return None, format_url_error(exc)


def run_diagnostics(
    config_path: Path,
    config: dict,
    opener: urllib.request.OpenerDirector,
    force_ipv4: bool,
    use_system_proxy: bool,
) -> int:
    base_url = str(config.get("base_url") or DEFAULT_BASE_URL).strip().rstrip("/")
    parsed = urllib.parse.urlparse(base_url)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)

    print(f"config_path={config_path}")
    print(f"base_url={base_url}")
    if not host:
        print("dns_error=base_url has no host; set base_url in config")
        return 1
    print(f"model={str(config.get('model', DEFAULT_MODEL)).strip() or DEFAULT_MODEL}")
    print(f"force_ipv4={force_ipv4}")
    print(f"proxy_mode={proxy_mode(config, use_system_proxy)}")
    print(f"fallback_to_direct={config_bool(config, 'fallback_to_direct', True)}")
    print(f"env_proxy_present={any(os.getenv(name) for name in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY'))}")

    try:
        addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        rendered = sorted({item[4][0] for item in addresses})
        print(f"dns={','.join(rendered)}")
    except OSError as exc:
        print(f"dns_error={exc}")
        return 1

    api_key = str(config.get("api_key", "")).strip()
    print(f"api_key_present={bool(api_key)}")
    print(f"api_key_length={len(api_key)}")

    unauth_status, unauth_body = probe_get(f"{base_url}/models", opener)
    print(f"unauth_models_probe_status={unauth_status}")
    print(f"unauth_models_probe_body={unauth_body[:300]}")

    auth_headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
        "Authorization": f"Bearer {api_key}",
    }
    auth_status, auth_body = probe_get(f"{base_url}/models", opener, auth_headers)
    print(f"auth_models_probe_status={auth_status}")
    print(f"auth_models_probe_body={auth_body[:300]}")

    if auth_status == 200:
        print("diagnosis=reachable_authenticated")
        return 0

    if uses_proxy_path(config, use_system_proxy) and config_bool(config, "fallback_to_direct", True):
        direct = direct_config(config)
        direct_opener = build_opener(direct, False)
        direct_status, direct_body = probe_get(f"{base_url}/models", direct_opener, auth_headers)
        print(f"direct_fallback_auth_models_probe_status={direct_status}")
        print(f"direct_fallback_auth_models_probe_body={direct_body[:300]}")
        if direct_status == 200:
            print("diagnosis=reachable_authenticated_via_direct_fallback")
            return 0

    if unauth_status in {200, 401, 403}:
        print("diagnosis=reachable_auth_failed")
        return 1

    print("diagnosis=network_error")
    return 1


def generate_image_bytes(
    config: dict,
    opener: urllib.request.OpenerDirector,
    prompt: str,
    size: str,
    image_paths: list[Path] | None = None,
    mask_path: Path | None = None,
) -> bytes:
    api_key = str(config["api_key"]).strip()
    base_url = str(config.get("base_url") or DEFAULT_BASE_URL).strip().rstrip("/")
    model = str(config.get("model", DEFAULT_MODEL)).strip() or DEFAULT_MODEL
    fields: dict[str, str] = {
        "model": model,
        "prompt": prompt,
        "size": size,
    }
    response_format = str(config.get("response_format", DEFAULT_RESPONSE_FORMAT)).strip()
    if response_format:
        fields["response_format"] = response_format

    image_paths = list(image_paths or [])
    files: list[tuple[str, Path]] | None = None
    if image_paths:
        field_name = "image" if len(image_paths) == 1 else "image[]"
        files = [(field_name, path) for path in image_paths]
        if mask_path is not None:
            files.append(("mask", mask_path))
        endpoint = f"{base_url}/images/edits"
    else:
        endpoint = f"{base_url}/images/generations"

    wants_b64 = response_format.lower() == "b64_json"
    response = {}
    for attempt in range(len(GENERATION_RETRY_DELAYS) + 1):
        try:
            if files is not None:
                response = post_multipart(endpoint, api_key, fields, files, opener)
            else:
                response = post_json(endpoint, api_key, fields, opener)
        except HTTPStatusError as exc:
            is_last_attempt = attempt == len(GENERATION_RETRY_DELAYS)
            if exc.status_code not in {408, 429, 500, 502, 503, 504} or is_last_attempt:
                raise
            delay = retry_delay_seconds(exc.retry_after, GENERATION_RETRY_DELAYS[attempt])
            print(
                f"OpenAI returned HTTP {exc.status_code}; retrying image generation in {delay}s "
                f"(attempt {attempt + 2}/{len(GENERATION_RETRY_DELAYS) + 1}).",
                file=sys.stderr,
            )
            time.sleep(delay)
            continue

        data = response.get("data")
        first = data[0] if isinstance(data, list) and data and isinstance(data[0], dict) else {}
        if not wants_b64 or first.get("b64_json") or attempt == len(GENERATION_RETRY_DELAYS):
            return extract_image_bytes(response, opener, api_key, base_url)

        time.sleep(3 * (attempt + 1))

    raise RuntimeError("Image generation did not return a response.")


def retry_delay_seconds(retry_after: str, fallback: int) -> int:
    """Honor a small numeric Retry-After while keeping retries bounded."""
    try:
        requested = int(str(retry_after).strip())
    except (TypeError, ValueError):
        requested = fallback
    return max(1, min(requested, 60))


def main() -> int:
    args = parse_args()
    config_path = Path(args.config).expanduser().resolve()
    try:
        config = load_config(config_path)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    prompt_text = ""
    if args.prompt_file:
        prompt_path = Path(args.prompt_file).expanduser()
        if not prompt_path.exists():
            print(f"Prompt file not found: {prompt_path}", file=sys.stderr)
            return 2
        prompt_text = prompt_path.read_text(encoding="utf-8-sig").strip()
    if not prompt_text:
        prompt_text = (args.prompt or "").strip()

    if not args.diagnose and (not prompt_text or not args.output):
        print("Missing required arguments: --prompt-file (preferred) or --prompt, plus --output.", file=sys.stderr)
        return 2

    image_paths = [Path(item).expanduser().resolve() for item in (args.image or [])]
    mask_path = Path(args.mask).expanduser().resolve() if args.mask else None
    if not args.diagnose:
        for path in image_paths + ([mask_path] if mask_path else []):
            if not path.is_file():
                print(f"Input image not found: {path}", file=sys.stderr)
                return 2
        if mask_path and not image_paths:
            print("--mask requires at least one --image.", file=sys.stderr)
            return 2

    force_ipv4 = config_bool(config, "force_ipv4", True) and not args.no_force_ipv4
    if force_ipv4:
        force_ipv4_dns()

    use_system_proxy = effective_use_system_proxy(config, args)
    opener = build_opener(config, use_system_proxy)
    if args.diagnose:
        return run_diagnostics(config_path, config, opener, force_ipv4, use_system_proxy)

    size = args.size or str(config.get("default_size", DEFAULT_SIZE)).strip() or DEFAULT_SIZE
    if args.response_format:
        config = dict(config)
        config["response_format"] = args.response_format
    try:
        image_bytes = generate_image_bytes(config, opener, prompt_text, size, image_paths, mask_path)
    except (urllib.error.URLError, TimeoutError, socket.timeout) as exc:
        if not should_fallback_to_direct(config, args, use_system_proxy):
            print(format_url_error(exc), file=sys.stderr)
            return 1
        print(f"Primary proxy path failed: {format_url_error(exc)}", file=sys.stderr)
        print("Retrying with direct connection because fallback_to_direct is true.", file=sys.stderr)
        try:
            image_bytes = generate_image_bytes(
                direct_config(config),
                build_opener(direct_config(config), False),
                prompt_text,
                size,
                image_paths,
                mask_path,
            )
        except (urllib.error.URLError, TimeoutError, socket.timeout) as retry_exc:
            print(format_url_error(retry_exc), file=sys.stderr)
            return 1
        except (RuntimeError, TimeoutError, ValueError) as retry_exc:
            print(str(retry_exc), file=sys.stderr)
            return 1
    except (RuntimeError, TimeoutError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image_bytes)
    print(str(output))
    print(f"preview_path={output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
