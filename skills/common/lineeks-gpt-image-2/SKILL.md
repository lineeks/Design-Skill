---
name: lineeks-gpt-image-2
description: Generate images with GPT-image-2 series models through an OpenAI-compatible gateway using a bundled Python script. One PNG per request, with proxy fallback and connectivity diagnostics. Use when the user names GPT-image-2 / gpt-image-2.6 models or asks to call a specific OpenAI-compatible image gateway; do not fall back to the platform's built-in image generation for these requests.
license: Apache-2.0
compatibility: Requires Python 3 and network access to an OpenAI-compatible images gateway; credentials live in config.json next to SKILL.md.
---

# GPT-image-2 image generation

Calls `POST {base_url}/images/generations`, one image per request, billed by the gateway.

## Scope

- Use when the user names a GPT-image-2 series model, or explicitly asks for an OpenAI-compatible image gateway.
- Do not use when the user simply says "draw me a picture": that goes to the platform's built-in image generation. Never call both for one request.
- The API key lives only in `<skill_dir>/config.json`. It must never appear in prompts, output file names, logs, replies, or commits.

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── config.json          # created locally, never committed or shipped
└── scripts/
    └── generate_image.py
```

`<skill_dir>` is the directory containing this SKILL.md. The script reads `config.json` beside it and uses only the Python standard library.

## Configuration

If `config.json` is missing, copy `config.example.json` and rename it (running the script once also creates a template and tells you to edit it):

```json
{
  "base_url": "https://your-gateway.example.com/v1",
  "api_key": "YOUR_API_KEY",
  "model": "gpt-image-2.6",
  "default_size": "1024x1024",
  "response_format": "b64_json",
  "force_ipv4": true,
  "use_system_proxy": true,
  "fallback_to_direct": true,
  "proxy": ""
}
```

- `base_url` has no default. Set the gateway's `/v1` endpoint; a missing value fails with `Missing base_url` instead of a silent 404.
- Without a usable `api_key` the script fails with `Missing API key`. Do not call it in that state; tell the user which field to fill.
- Models: `gpt-image-2.6` (default), `gpt-image-2.6-flare`, `gpt-image-2.6-sunburst`, `gpt-image-2.6-4k`.

## Workflow

1. **Write the prompt to a UTF-8 file first**: `<output_dir>/prompts/<ascii-name>.txt`. Non-ASCII prompts passed on a command line are easily mangled; use `--prompt` only for short ASCII prompts.
2. Run the script with absolute paths:

```bash
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<output_dir>/prompts/glass-cup.txt" --output "<output_dir>/glass-cup.png" --size 1024x1024
```

3. On success the last stdout line is `preview_path=<absolute path>`. Deliver that file.
4. Optional flags: `--size`, `--response-format`, `--config`, `--use-system-proxy`, `--no-system-proxy`, `--no-direct-fallback`, `--no-force-ipv4`.
5. On failure, run diagnostics first instead of hand-writing curl or inline Python:

```bash
python "<skill_dir>/scripts/generate_image.py" --diagnose
```

## Sizes

| Use / ratio | `--size` |
| --- | --- |
| 1:1, avatar, product shot, card | `1024x1024` |
| Landscape 16:9, 3:2, 4:3, 1.91:1, banner | `1536x1024` |
| Portrait 4:5, 3:4, 2:3, 9:16, poster, cover | `1024x1536` |

The endpoint normally supports only these three sizes. For extreme ratios (1:3, 3:1), use the closest size and say that the ratio is approximate; if the gateway rejects a size, fall back to `1024x1024`.

## Multiple images

One request returns one image. For N images, call the script N times with a numbered file name (`poster-1.png`, `poster-2.png`) and a distinct prompt for each. Do not reuse one prompt to fake variety.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `Missing base_url` / `Missing API key` | Fill the field in `config.json` |
| HTTP 401 | Key is invalid or revoked; use another token |
| HTTP 403 mentioning GPT-image-2 | Token has no access to this model group |
| HTTP 404 | `base_url` is wrong (missing or extra `/v1`), or the gateway does not expose `/images/generations` |
| HTTP 503 `No available compatible accounts` | Gateway has no upstream account right now; the script already backs off and retries. Changing proxy or key will not help |
| `WinError 10061` | Local system proxy is stale; keep `fallback_to_direct` or pass `--no-system-proxy` |
| DNS resolution failure | Keep `use_system_proxy: true`; fix the proxy itself first |
| Response has `url` but no `b64_json` | The script downloads it; same-domain URLs get the Bearer header |

`diagnosis=reachable_authenticated` means network and key both work; `reachable_auth_failed` points at configuration or the key; `network_error` points at network or the address.

## Delivering the result

After generation, give the user the absolute path from `preview_path`, plus the size, ratio, and where the file was saved. Choose the presentation that fits the platform:

- Rich media cards: `<RichMediaCard>{"refs":["<absolute path>"]}</RichMediaCard>`
- Image attachment / image block: attach the generated image and state its file name and absolute path
- Local image preview: hand `preview_path` to the preview capability
- Text-only channel: give the absolute path, and copy the file into the current working directory if the user needs it there

Do not rename or overwrite existing image files, and do not reuse one prompt to produce "several different" images.
