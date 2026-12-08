# 各平台 Skill 约定

本文件记录各平台在本机实际目录核对过的差异，作为 `tools/agents.json` 与 `platforms/` 的依据。
（原 `docs/agents.md` 已改名；与根目录 `AGENTS.md` 分开，避免大小写不敏感文件系统上混淆。）

## 通用

- 所有平台都以 `SKILL.md` 的 frontmatter `name` + `description` 作为发现与触发依据，正文只在触发后加载。
- `skills/common/` 的正文与平台附录用英文；仓库文档用中文。
- 直装会把 `platforms/<agent>.appendix.md` 追加到已安装的 `SKILL.md`；手工 `cp -R` 不会，需要平台硬性规则时用安装脚本。
- 正文控制在 500 行内，细节放 `references/`（按需加载）。
- 不再为同一个 Skill 维护整份平台副本：差异写附录。平台专属目录只放“平台独有能力”。

## 豆包 Doubao Work

- 目录：`<workspace>/.doubao/agent_mode/workspace/.user_skills/<skill>/`
- 结构：`SKILL.md` + 资源目录（`scripts/`、`references/`、`assets/`）
- frontmatter：`name`、`description`；description 决定触发（当前统一英文，中文提示同样可以命中）。
- 差异：图片交付走 `<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>`，不要用 `present_files`；`present_files` 只用于文档类产物。回复用中文。
- 会话重启后才会重新加载 Skill 元数据。
- 豆包的行为差异由 `skills/common/<skill>/platforms/doubao.appendix.md` 承载，不再维护 `skills/doubao/` 副本。

## OpenAI Codex

- 目录：`~/.codex/skills/<skill>/`（Windows `%USERPROFILE%\.codex\skills\`）
- 结构：`SKILL.md` + `agents/openai.yaml`
- `openai.yaml`：`interface.display_name`、`interface.short_description`、`interface.default_prompt`、`policy.allow_implicit_invocation`
- 调用方式：`$<skill-name>` 显式引用，或自然语言命中 description
- 差异：生成图片后把 `preview_path` 交给 Codex 的预览能力，回复里给绝对路径

## Claude Code

- 目录：`~/.claude/skills/<skill>/`（Windows `%USERPROFILE%\.claude\skills\`）
- 结构：`SKILL.md` + 资源目录；可选 frontmatter 如 `version`、`license`、`compatibility`
- 触发：完全依赖 description，正文不写「何时使用」章节
- 差异：交付以绝对路径和文件复制为主，不假设有富媒体卡片
- 也可以从插件市场安装：仓库根的 `.claude-plugin/marketplace.json` 只暴露 `skills/common/`，不带平台附录

## WorkBuddy

- 目录：`~/.workbuddy/skills/<skill>/`（Windows `%USERPROFILE%\.workbuddy\skills\`）
- frontmatter 在 `name` / `description` / `license` 之外，常见扩展字段：
  `version`、`origin`（如 `custom`）、`display_name`、`display_name_en`、`description_zh`、`description_en`、`visibility`（如 `public`）
- `version` 由增强构建从 [`VERSION`](../VERSION) 注入；直装只复制源文件，不注入。需要完整字段时用 `python tools/install.py --agents workbuddy`。
- 平台侧还会生成 `_icon.jpg`、`_skillhub_meta.json`，不需要仓库提供
- 差异：图片作为结果附件/图片块给出

## 新增平台

1. 在 [`tools/agents.json`](../tools/agents.json) 的 `agents` 数组加一条：`id`、`label`、`appendix`、`frontmatter`、`files`、`install.windows` / `install.posix`。
2. 在用到差异的 Skill 里补 `platforms/<id>.appendix.md`。
3. 更新 `tools/install.ps1` / `tools/install.sh` 的 `ValidateSet` 与 `TARGETS`。
4. 在 `.github/workflows/ci.yml` 的安装冒烟测试里加一条断言。
