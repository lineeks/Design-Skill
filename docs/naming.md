# 命名规范

适用于本仓库所有目录、文件、分支与提交信息。规则优先于个人习惯；与已有文件冲突时以本文件为准。

## 目录

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| Skill 目录 | 直接放在 `skills/<name>/`，不设 `common` 或平台 scope | `skills/lineeks-gpt-image-2/` |
| Skill 目录名 | `<领域>-<功能>`，小写、短横线、纯 ASCII，≤ 4 段；必须与 frontmatter `name` 完全一致 | `lineeks-gpt-image-2`、`brand-poster-kit` |
| Skill 资源 | `scripts/`、`references/`、`assets/`，按需创建 | `scripts/generate_image.py` |
| 工具脚本目录 | `tools/`；共用逻辑放 `tools/_lib.py`，校验与脚手架也在其中 | `tools/check.py`、`tools/new-skill.py` |
| 测试 | `tests/`，文件 `test_<主题>.py` | `tests/test_generate_image.py` |
| 新 Skill 模板 | `tools/template/SKILL.md`（固定位置，不放进 `skills/`） | — |
| 文档 | `docs/` + 短横线小写英文；单个 Skill 的简介放 `docs/skills/<skill>.md` | `docs/install.md` |
| README 示意图 | `docs/assets/`，静态 SVG，小写短横线英文，文件名带语言后缀 | `docs/assets/readme-workflow-zh.svg` |
| Agent 安装索引 | 固定在仓库根目录 | `agent-install.md` |
| CI 与分发 | `.github/workflows/`、`.claude-plugin/marketplace.json` | — |

不要创建 `skills/common/`、`skills/<agent-id>/`、`platforms/`、`agents/` 或 `dist/`。平台差异写进正文的自适应交付说明；安装只是 Agent 复制目录。仓库不提供安装脚本。

`docs/platforms.md` 记录平台安装目录；不要再使用 `docs/agents.md`，以免与根 `AGENTS.md` 在大小写不敏感文件系统上混淆。

## 文件

| 类型 | 规则 | 示例 |
| --- | --- | --- |
| Skill 入口 | 固定 `SKILL.md`（大写） | — |
| Python 脚本 | snake_case，动词开头，纯 ASCII | `generate_image.py`、`new-skill.py` |
| 配置模板 | `config.example.json` | — |
| 本地密钥配置 | `config.json`（git 忽略，绝不入库） | — |
| 输出图片 | `<用途>-<序号>.png`，纯 ASCII | `poster-1.png` |
| 提示词临时文件 | `prompts/<用途>.txt`（git 忽略） | `prompts/glass-cup.txt` |
| 版本 | `VERSION`（唯一来源，`MAJOR.MINOR.PATCH`） | `0.8.0` |
| 变更记录 | `CHANGELOG.md` | — |
| 许可 | `LICENSE` | — |

禁止：中文文件名、空格、大写混用、emoji、日期戳（`xxx-2026-12-08.md` 这类）。

## 语言

- `skills/` 下的 `SKILL.md`、脚本、脚本注释与错误信息全部用英文。
- `docs/`、`README.md`、`README-EN.md`、`CONTRIBUTING.md`、`AGENTS.md`、`CLAUDE.md` 可用中文或英文。
- 提交信息、PR 标题/描述与代码注释用英文。
- 文件名一律 ASCII，与内容语言无关。

## 分支与版本

本仓库采用**主干开发**：`main` 是主干兼默认分支，所有变更通过短生命周期分支 + PR 进入。

| 对象 | 规则 |
| --- | --- |
| 主干 / 默认分支 | `main`，只接受 PR 合并；需要 1 个协作者批准、CI 全绿、分支为最新 |
| 功能分支 | `feat/<skill-name>-<topic>`、`fix/<topic>`、`docs/<topic>`，从 `main` 切出，合并后删除 |
| 合并方式 | Squash 或 rebase，保持线性历史；禁止 merge commit |
| 保护规则 | 禁止 force push 与删除；管理员可绕过（仅用于紧急修复，并在 PR 中说明） |
| 历史分支 | `dev` 已删除；其提交仍保留在 `main` 历史中，新工作从 `main` 切分支 |
| 标签 | `v<major>.<minor>.<patch>`，打在 `main`，与 `VERSION` 一致 |
| 版本推进 | 新增 Skill 或结构变更 → minor；修 bug → patch；破坏性改名 → major |
| 版本写入 | 只改 `VERSION` 与 `CHANGELOG.md`；Skill frontmatter 不写版本号，也没有构建注入 |
| 禁止 | force push、改写已推送历史、rebase 远端分支 |

## 提交信息

格式：`<type>(<scope>): <summary>`，summary 用英文。

- `type`：`feat` / `fix` / `refactor` / `docs` / `chore` / `test`
- `scope`：`skill 名` 或模块名（`check`、`docs`、`ci`），可省略
- 摘要一句话，不加句号；提交信息、PR 描述与代码注释一律英文

示例：

```
feat(lineeks-gpt-image-2): support OPENAI_API_KEY
feat(lineeks-gpt-image-2): switch to the official OpenAI Images API
refactor: flatten skills to the Agent Skills standard
docs: update install instructions
```

一次提交只做一件事；改目录与改内容分开提交。

## 单一来源

一个 Skill 只有一个目录、一份 `SKILL.md`。平台差异不复制 Skill、不建平台目录；如果某个能力只适用于一个平台，它就不属于这个通用 Skill 仓库。
