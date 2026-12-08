# Changelog

本文件记录仓库的版本变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 `MAJOR.MINOR.PATCH`，以 [`VERSION`](VERSION) 为唯一事实来源，发布时在 `main` 上打 `v<VERSION>` tag。

## [Unreleased]

### Changed

- 文档对齐主干开发：`main` 为默认主干，变更经 PR 合并（1 个协作者批准 + CI 全绿 + 线性历史）；`dev` 已删除，历史提交保留在 `main` 中。
- README 精简为落地页（安装只需一条交给 Agent 的提示词），新增英文版 `README-EN.md` 与 Agent 安装索引 `docs/agent-install.md`。
- 整理根目录：`install.ps1` / `install.sh`、`agents.json` 与 `template/` 移入 `tools/`，根目录只保留文档、配置与顶层目录。

## [0.6.0] - 2026-12-08

### Added

- 根目录 `LICENSE`（Apache-2.0）。
- `.gitattributes`：脚本与文档统一 LF，避免 Windows 克隆后 `install.sh` 因 CRLF 无法执行。
- `VERSION` 与 `CHANGELOG.md`；`tools/build.py` 从 `VERSION` 注入 frontmatter `version`，删除 `agents.json` 中重复的版本字段。
- `.github/workflows/ci.yml`：构建、校验、测试、直装冒烟测试。
- `tests/` 与 `pyproject.toml`（pytest + ruff）。
- `template/SKILL.md` 与 `tools/new-skill.py` 脚手架。
- `.claude-plugin/marketplace.json`：Claude Code 插件市场分发（只覆盖 `common`）。
- `docs/install.md`、`docs/skills/lineeks-gpt-image-2.md`、`CONTRIBUTING.md`。
- Skill frontmatter 增加 `license` 与 `compatibility`。

### Changed

- `skills/common/lineeks-gpt-image-2` 正文与平台附录改为英文；正文保持平台中立。
- 直装脚本改为「复制 Skill 后追加 `platforms/<agent>.appendix.md`，再删除 `platforms/`」，与增强构建行为一致。
- `tools/` 共用 `_lib.py` 中的注册表读取、frontmatter 解析与名称校验；`check.py` 增加源目录校验、显式密钥正则与附录内容比对。
- 文档重组：README 改为落地页，安装细节移入 `docs/install.md`，Skill 详情与分平台安装 Prompt 移入 `docs/skills/`。
- `docs/agents.md` 改名 `docs/platforms.md`（大小写不敏感文件系统上会与根 `AGENTS.md` 混淆）。
- `docs/adding-a-skill.md` 并入 `CONTRIBUTING.md`。

### Removed

- `skills/doubao/lineeks-gpt-image-2/`：与 `common` 逐字节重复的出图脚本与配置，改由平台附录承载豆包差异。

## [0.5.0]

- 新增 `docs/naming.md` 命名规范；落地豆包专属版本并固定 `common` 先行、平台专属覆盖的顺序。

## [0.4.0]

- `skills/` 按投放范围分区，`common/` 全平台、`<agent-id>/` 平台专属，安装脚本按 scope 自动过滤。

## [0.3.0]

- 源目录改为跨平台直接可用（`agents/openai.yaml` 内置、交付方式自适应），新增 `install.ps1` / `install.sh` 与 `AGENTS.md`，构建降级为可选增强。

## [0.2.0]

- 改为 `skills/` + `platforms/` 多平台结构，加入构建与安装工具。

## [0.1.0]

- 单 Skill、单平台（豆包）。
