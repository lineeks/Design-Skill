## 平台适配：WorkBuddy

- 安装位置：`%USERPROFILE%\.workbuddy\skills\lineeks-gpt-image-2`（posix 为 `~/.workbuddy/skills/lineeks-gpt-image-2`）。
- 本包的 frontmatter 已包含 WorkBuddy 需要的扩展字段：`version`、`origin`、`display_name`、`display_name_en`、`description_zh`、`description_en`、`visibility`。
- 展示：生成后把图片作为结果附件/图片块交给用户，说明文件名、尺寸与绝对路径；中文回复，英文同步出现在 `description_en` 之类元数据里即可，正文无需双语。
- 该平台的 `_icon.jpg`、`_skillhub_meta.json` 由平台侧生成，本仓库不提供。
