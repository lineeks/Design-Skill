## 平台适配：豆包（Doubao Work）

- 安装位置：`%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2`，重启会话后按 description 触发。
- 交付：本地图片一律用富媒体卡片，不要用 `present_files`：

```
<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>
```

- 回复用中文；不要把 API key 贴进回复。
- 运行时优先用系统 Python（`python`），命令在 PowerShell 中执行，路径用双引号包裹。
