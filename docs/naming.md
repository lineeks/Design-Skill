# 命名规范

适用于本仓库所有目录、文件、分支与提交信息。规则优先于个人习惯；与已有文件冲突时以本文件为准。

## 目录

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| 投放范围目录 | 固定为 `common` 或平台 id，全小写 | `skills/common/`、`skills/doubao/` |
| Skill 目录 | `<领域>-<功能>`，小写、短横线、纯 ASCII，≤ 4 段 | `lineeks-gpt-image-2`、`brand-poster-kit` |
| Skill 目录名 | 必须与 `SKILL.md` frontmatter 的 `name` 完全一致 | — |
| 平台专属副本 | 沿用同一 skill 名，安装在同平台时**覆盖** common 版 | `skills/doubao/lineeks-gpt-image-2/` |
| 平台独有能力 | 仅当语义确实不同才加平台后缀 | `skills/doubao/card-render-doubao/` |
| 工具脚本目录 | `tools/` | `tools/build.py` |
| 校验脚本 | `tools/check.py` | — |
| 文档 | `docs/` + 短横线小写英文 | `docs/naming.md` |
| 构建产物 | `dist/<agent-id>/<skill-name>/`，不入库 | `dist/doubao/lineeks-gpt-image-2/` |

## 文件

| 类型 | 规则 | 示例 |
| --- | --- | --- |
| Skill 入口 | 固定 `SKILL.md`（大写） | — |
| Codex 元数据 | 固定 `agents/openai.yaml` | — |
| 平台片段 | `platforms/<agent-id>.appendix.md` | `platforms/codex.appendix.md` |
| 平台专用附加文件 | `platforms/<agent-id>.<文件名>` | `platforms/codex.openai.yaml` |
| Python 脚本 | snake_case，动词开头，纯 ASCII | `generate_image.py`、`build.py` |
| 配置模板 | `config.example.json` | — |
| 本地密钥配置 | `config.json`（git 忽略，绝不入库） | — |
| 输出图片 | `<用途>-<序号>.png`，纯 ASCII | `poster-1.png` |
| 提示词临时文件 | `prompts/<用途>.txt`（git 忽略） | `prompts/glass-cup.txt` |

禁止：中文文件名、空格、大写混用、emoji、日期戳（`xxx-2026-12-08.md` 这类）。内容可以中文，文件名不行。

## 分支与版本

| 对象 | 规则 |
| --- | --- |
| 开发分支 | `dev` |
| 发布分支 | `main`，只接受 `dev` 快进合并 |
| 功能分支 | `feat/<skill-name>-<要点>`，仅在不便直推 `dev` 时使用 |
| 标签 | `v<major>.<minor>.<patch>`，打在 `main` |
| 版本推进 | 新增 Skill 或结构变更 → minor；修 bug → patch；破坏性改名 → major |
| 禁止 | force push、改写已推送历史、rebase 远端分支 |

## 提交信息

格式：`<type>(<scope>): <摘要>`

- `type`：`feat` / `fix` / `refactor` / `docs` / `chore` / `test`
- `scope`：`skill 名` 或模块名（`build`、`install`、`docs`），可省略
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

安装与构建时的覆盖顺序固定为：**先 `common`，后平台专属目录**。平台专属同名 Skill 最终生效。若发现某 Skill 在 `common` 与多个平台目录同时存在且内容分叉，视为维护债，应回到 `platforms/<agent>.appendix.md` 收敛差异。
