---
name: lineeks-gpt-image-2
description: Generate and edit images through OpenAI's official Images API (GPT-image-2 series) with a bundled Python script. Text-to-image or reference-image edits, one PNG per request, with proxy fallback and connectivity diagnostics. Use when the user names GPT-image-2 / gpt-image-2 models or asks for OpenAI's official image API; do not fall back to the platform's built-in image generation for these requests.
license: Apache-2.0
compatibility: Requires Python 3 and network access to api.openai.com; set OPENAI_API_KEY or api_key in config.json.
---

# GPT-image-2 image generation

Calls the official OpenAI Images API: `POST https://api.openai.com/v1/images/generations` for text-to-image, or `POST https://api.openai.com/v1/images/edits` when `--image` is passed. One image per request, billed by OpenAI.

## Scope

- Use when the user names a GPT-image-2 series model, or explicitly asks for OpenAI's official image API.
- Do not use when the user simply says "draw me a picture": that goes to the platform's built-in image generation. Never call both for one request.
- The API key lives only in `<skill_dir>/config.json` or the `OPENAI_API_KEY` environment variable. It must never appear in prompts, output file names, logs, replies, or commits.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 stdlib, a configured API key, and HTTPS to `base_url` | Write the prompt file, run `scripts/generate_image.py` for text-to-image or reference-image edits, and deliver the PNG |
| 2. Prompt-only | No API key or the endpoint is unreachable | Write the finished prompt and size to `<output_dir>/prompts/<ascii-name>.txt`, report the missing capability, and give the exact command to run once resolved |
| 3. Blocker | Even the prompt cannot be delivered, or diagnostics fail | Run `--diagnose`, report the failing check, and stop; never claim an image was generated |

Do not switch to a host's built-in image tool silently. If the user explicitly agrees to that fallback, hand over the finished prompt; otherwise report the blocker for tier 1.

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── config.json          # created locally, never committed or shipped
├── references/
│   └── prompt-craft.md
└── scripts/
    └── generate_image.py
```

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/prompt-craft.md`](references/prompt-craft.md) | Step 1, before writing most prompts | Six-block prompt structure, category patterns, text-in-image rules, preservation constraints, and the realism polish template |

`<skill_dir>` is the directory containing this SKILL.md. The script reads `config.json` beside it and uses only the Python standard library.

## Configuration

If `config.json` is missing, copy `config.example.json` and rename it (running the script once also creates a template and tells you to edit it):

```json
{
  "base_url": "https://api.openai.com/v1",
  "api_key": "YOUR_API_KEY",
  "model": "gpt-image-2",
  "default_size": "1024x1024",
  "response_format": "",
  "force_ipv4": true,
  "use_system_proxy": true,
  "fallback_to_direct": true,
  "proxy": ""
}
```

- `base_url` defaults to the official endpoint. Leave it as is unless you need a proxy or a compatible endpoint.
- Set `api_key` in `config.json`, or export `OPENAI_API_KEY`. A non-placeholder `api_key` wins; otherwise the environment variable is used.
- `model` must be an image model available to your OpenAI account. The default is `gpt-image-2`.
- Leave `response_format` empty for official GPT Image models. Set it only when the endpoint requires a specific format.

## Workflow

1. **Write the prompt to a UTF-8 file first**: `<output_dir>/prompts/<ascii-name>.txt`. Shape the prompt with [`references/prompt-craft.md`](references/prompt-craft.md): keep it concrete, name the subject and medium, and state what must not change. Non-ASCII prompts passed on a command line are easily mangled; use `--prompt` only for short ASCII prompts.
2. Run the script with absolute paths:

```bash
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<output_dir>/prompts/glass-cup.txt" --output "<output_dir>/glass-cup.png" --size 1024x1024
```

3. On success the last stdout line is `preview_path=<absolute path>`. Deliver that file.
4. Optional flags: `--image`, `--mask`, `--size`, `--response-format`, `--config`, `--use-system-proxy`, `--no-system-proxy`, `--no-direct-fallback`, `--no-force-ipv4`.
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

The official API normally supports these three sizes. For extreme ratios (1:3, 3:1), use the closest size and say that the ratio is approximate; if the API rejects a size, fall back to `1024x1024`.

## Editing with reference images

Pass one or more reference images with `--image`; the script switches to multipart `POST {base_url}/images/edits`. A single image is sent as `image`; multiple images are sent as repeated `image[]` fields in the order given, so refer to them as "image 1", "image 2" in the prompt. `--mask` adds an inpainting mask and requires at least one `--image`.

```bash
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<output_dir>/prompts/wall-edit.txt" --image "<input>/wall.png" --image "<input>/reference.png" --output "<output_dir>/wall-edit.png" --size 1536x1024
```

- Keep the base subject as the first `--image`; later images are style, layout, or detail references.
- Use the "Preserve and refine" and "Realism polish template" sections of [`references/prompt-craft.md`](references/prompt-craft.md): lock the original first, then state only the allowed change.
- The script posts the standard OpenAI edit fields (`model`, `prompt`, `size`, optional `response_format`, `image`/`image[]`, `mask`). If a compatible gateway expects a different multi-image field name, adjust `generate_image_bytes` in the script rather than renaming files in the prompt.

## Multiple images

One request returns one image. For N images, call the script N times with a numbered file name (`poster-1.png`, `poster-2.png`) and a distinct prompt for each. Do not reuse one prompt to fake variety.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `Missing API key` | Set `api_key` in `config.json` or export `OPENAI_API_KEY` |
| HTTP 401 | Key is invalid or revoked; use another key |
| HTTP 403 | The key or account cannot access the requested model |
| HTTP 404 | `base_url` or `model` is wrong; check both |
| HTTP 429 | Rate limit or quota; wait and retry, or check the account plan |
| `WinError 10061` | Local system proxy is stale; keep `fallback_to_direct` or pass `--no-system-proxy` |
| DNS resolution failure | Keep `use_system_proxy: true`; fix the proxy itself first |
| Response has `url` but no `b64_json` | The script downloads it; same-domain URLs get the Bearer header |

`diagnosis=reachable_authenticated` means network and key both work; `reachable_auth_failed` points at configuration or the key; `network_error` points at network or the address.

## Delivering the result

After generation, give the user the absolute path from `preview_path`, plus the size, ratio, and where the file was saved. Prefer the richest presentation the platform supports:

- Rich media cards: `<RichMediaCard>{"refs":["<absolute path>"]}</RichMediaCard>`
- Image attachment / image block: attach the generated image and state its file name and absolute path
- Local image preview: hand `preview_path` to the preview capability
- Text-only channel: give the absolute path, and copy the file into the current working directory if the user needs it there

Reply in the language the user writes in. Group several images in one message when the channel supports it. Do not rename or overwrite existing image files, do not paste the API key, and do not reuse one prompt to produce "several different" images.
