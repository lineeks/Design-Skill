## Platform adaptation: Codex

- This package ships `agents/openai.yaml` (`interface.display_name`, `interface.short_description`, `interface.default_prompt`, and `policy.allow_implicit_invocation`).
- Install location: `~/.codex/skills/lineeks-gpt-image-2` (Windows: `%USERPROFILE%\.codex\skills\lineeks-gpt-image-2`).
- Invocation: ask for "lineeks-gpt-image-2" in natural language, or reference it explicitly as `$lineeks-gpt-image-2`.
- Delivery: pass `preview_path` to Codex's image preview and give the absolute path in the reply. Do not switch to the platform's built-in image generation.
