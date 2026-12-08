# 命名规范

适用于本仓库所有目录、文件、分支与提交信息。规则优先于个人习惯；与已有文件冲突时以本文件为准。

## 目录

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| 投放范围目录 | 固定为 `common` 或平台 id，全小写 | `skills/common/`、`skills/codex/` |
| Skill 目录 | `<领域>-<功能>`，小写、短横线、纯 ASCII，≤ 4 段 | `lineeks-gpt-image-2`、`brand-poster-kit` |
| Skill 目录名 | 必须与 `SKILL.md` frontmatter 的 `name` 完全一致 | — |
| 平台专属 Skill | 沿用同一 skill 名，安装在同平台时**整包覆盖** common 版 | `skills/codex/<skill-name>/` |
| 平台独有能力 | 仅当语义确实不同才放平台目录 | `skills/doubao/card-render/` |
| 工具脚本目录 | `tools/`；共用逻辑放 `tools/_lib.py`，安装脚本、注册表与模板也在其中 | `tools/build.py`、`tools/install.sh` |
| 测试 | `tests/`，文件 `test_<主题>.py` | `tests/test_build.py` |
| 新 Skill 模板 | `tools/template/SKILL.md`（固定位置，不放进 `skills/`） | — |
| 文档 | `docs/` + 短横线小写英文；单个 Skill 的详情放 `docs/skills/<skill>.md` | `docs/install.md` |
| CI 与分发 | `.github/workflows/`、`.claude-plugin/marketplace.json` | — |
| 构建产物 | `dist/<agent-id>/<skill-name>/`，不入库 | `dist/codex/lineeks-gpt-image-2/` |

`docs/platforms.md` 记录平台差异；不要再使用 `docs/agents.md`，以免与根 `AGENTS.md` 在大小写不敏感文件系统上混淆。

## 文件

| 类型 | 规则 | 示例 |
| --- | --- | --- |
| Skill 入口 | 固定 `SKILL.md`（大写） | — |
| Codex 元数据 | 固定 `agents/openai.yaml` | — |
| 平台片段 | `platforms/<agent-id>.appendix.md` | `platforms/doubao.appendix.md` |
| 平台专用附加文件 | `platforms/<agent-id>.<文件名>` | `platforms/codex.openai.yaml` |
| Python 脚本 | snake_case，动词开头，纯 ASCII | `generate_image.py`、`new-skill.py` |
| 配置模板 | `config.example.json` | — |
| 本地密钥配置 | `config.json`（git 忽略，绝不入库） | — |
| 输出图片 | `<用途>-<序号>.png`，纯 ASCII | `poster-1.png` |
| 提示词临时文件 | `prompts/<用途>.txt`（git 忽略） | `prompts/glass-cup.txt` |
| 版本 | `VERSION`（唯一来源，`MAJOR.MINOR.PATCH`） | `0.6.0` |
| 变更记录 | `CHANGELOG.md` | — |
| 许可 | `LICENSE` | — |

禁止：中文文件名、空格、大写混用、emoji、日期戳（`xxx-2026-12-08.md` 这类）。

## 语言

- `skills/common/` 下的 `SKILL.md` 与 `platforms/*.appendix.md` 用英文。
- `docs/`、`README.md`、`CONTRIBUTING.md`、`AGENTS.md`、`CLAUDE.md` 可用中文。
- 文件名一律 ASCII，与内容语言无关。

## 分支与版本

本仓库采用**主干开发**：`main` 是主干兼默认分支，所有变更通过短生命周期分支 + PR 进入。

| 对象 | 规则 |
| --- | --- |
| 主干 / 默认分支 | `main`，只接受 PR 合并；需要 1 个协作者批准、CI 全绿、分支为最新 |
| 功能分支 | `feat/<skill-name>-<要点>`、`fix/<要点>`、`docs/<要点>`，从 `main` 切出，合并后删除 |
| 合并方式 | Squash 或 rebase，保持线性历史；禁止 merge commit |
| 保护规则 | 禁止 force push 与删除；管理员可绕过（仅用于紧急修复，并在 PR 中说明） |
| 历史分支 | `dev` 已删除；其提交仍保留在 `main` 历史中，新工作从 `main` 切分支 |
| 标签 | `v<major>.<minor>.<patch>`，打在 `main`，与 `VERSION` 一致 |
| 版本推进 | 新增 Skill 或结构变更 → minor；修 bug → patch；破坏性改名 → major |
| 版本写入 | 只改 `VERSION` 与 `CHANGELOG.md`；构建时注入 frontmatter，不手写平台版本号 |
| 禁止 | force push、改写已推送历史、rebase 远端分支 |

## 提交信息

格式：`<type>(<scope>): <摘要>`

- `type`：`feat` / `fix` / `refactor` / `docs` / `chore` / `test`
- `scope`：`skill 名` 或模块名（`build`、`install`、`docs`、`ci`），可省略
- 摘要一句话，中文或英文皆可，不加句号

示例：

```
feat(lineeks-gpt-image-2): 新增 --prompt-file 参数
feat(doubao): 落地豆包专属版本
refactor: skills 按投放范围分区
docs: 新增命名规范
```

一次提交只做一件事；改目录与改内容分开提交。

## 命名冲突的处理顺序

安装与构建时的覆盖顺序固定为：**先 `common`，后平台专属目录**。平台专属同名 Skill 整包覆盖 common。

同一 Skill 在 `common` 与多个平台目录同时存在且内容分叉，视为维护债：把平台差异收敛到 `platforms/<agent>.appendix.md`，删除平台副本。豆包曾整份复制出图脚本，已在 0.6.0 收敛。
