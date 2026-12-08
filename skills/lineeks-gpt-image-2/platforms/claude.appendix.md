## 平台适配：Claude Code

- 安装位置：`~/.claude/skills/lineeks-gpt-image-2`（Windows 为 `%USERPROFILE%\.claude\skills\lineeks-gpt-image-2`）。
- 该目录下只需 `SKILL.md` 与随附的 `scripts/`、`config.example.json`；Claude Code 依据 description 自动决定是否加载。
- 交付：把生成图的绝对路径写进回复，必要时用 `cp` 复制到当前工作目录再说明位置；不要在回复里内联 base64。
- 运行脚本前先确认 `python3`（或 `python`）可用；无外网代理时加 `--no-system-proxy`。
