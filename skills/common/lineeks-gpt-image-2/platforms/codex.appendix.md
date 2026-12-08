## 平台适配：Codex

- 本包已附带 `agents/openai.yaml`（`interface.display_name`、`short_description`、`default_prompt`，以及 `policy.allow_implicit_invocation`）。
- 安装位置：`~/.codex/skills/lineeks-gpt-image-2`（Windows 为 `%USERPROFILE%\.codex\skills\lineeks-gpt-image-2`）。
- 调用：直接说「用 lineeks-gpt-image-2 出一张图」，或以 `$lineeks-gpt-image-2` 显式引用。
- 交付：运行成功后把 `preview_path` 传给 Codex 的图片预览能力，并在回复中给出绝对路径。不要改用平台内置 image generation。
