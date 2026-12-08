# 各平台 Skill 约定

在本机实际目录核对过的差异，作为 `agents.json` 与 `platforms/` 的依据。

## 豆包 Doubao Work

- 目录：`<workspace>/.doubao/agent_mode/workspace/.user_skills/<skill>/`
- 结构：`SKILL.md` + 资源目录（`scripts/`、`references/`、`assets/`）
- frontmatter：`name`、`description` 两个字段即可，description 决定触发，中文即可
- 差异：图片交付走 `<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>`，不要用 `present_files`；`present_files` 只用于文档类产物
- 会话重启后才会重新加载 Skill 元数据

## OpenAI Codex

- 目录：`~/.codex/skills/<skill>/`（Windows `%USERPROFILE%\.codex\skills\`）
- 结构：`SKILL.md` + `agents/openai.yaml`
- `openai.yaml`：`interface.display_name`、`interface.short_description`、`interface.default_prompt`、`policy.allow_implicit_invocation`
- 调用方式：`$<skill-name>` 显式引用，或自然语言命中 description
- 差异：生成图片后把 `preview_path` 交给 Codex 的预览能力，回复里给绝对路径

## Claude Code

- 目录：`~/.claude/skills/<skill>/`（Windows `%USERPROFILE%\.claude\skills\`）
- 结构：`SKILL.md` + 资源目录；样例中可见 `version`、`metadata.requires.bins` 等可选 frontmatter
- 触发：完全依赖 description，正文不写「何时使用」章节
- 差异：交付以绝对路径和文件复制为主，不假设有富媒体卡片

## WorkBuddy

- 目录：`~/.workbuddy/skills/<skill>/`（Windows `%USERPROFILE%\.workbuddy\skills\`）
- frontmatter 在基础 `name`/`description` 之外，常见扩展字段：
  `version`、`origin`（如 `custom`）、`display_name`、`display_name_en`、`description_zh`、`description_en`、`visibility`（如 `public`）
- 平台侧还会生成 `_icon.jpg`、`_skillhub_meta.json`，不需要仓库提供
- 差异：图片作为结果附件/图片块给出

## 通用约定

- 所有平台都以 `SKILL.md` 的 YAML frontmatter `name` + `description` 作为发现与触发依据，正文只在触发后加载
- 正文控制在 500 行内，细节放 `references/`
- 不要在每个平台目录里重复维护正文：改 `skills/<skill>/SKILL.md`，改完重新 `build`
