# 贡献指南

## 环境

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install pytest ruff
```

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest ruff
```

提交前跑一遍：

```powershell
python tools/build.py
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

`check.py` 同时校验源目录（名称、ASCII 文件名、附录归属、密钥）与 `dist/` 产物，所以必须先 build。

## 选投放范围

| 条件 | 放哪里 |
| --- | --- |
| Skill 能在所有平台跑，正文不需要平台分支 | `skills/common/<skill>/` |
| 只有某个平台能跑，或交付方式与通用版本质不同 | `skills/<agent-id>/<skill>/` |
| 同一个 Skill 只是平台说明不同 | 留在 `common`，写 `platforms/<agent>.appendix.md` |

平台 id：`doubao`、`codex`、`claude`、`workbuddy`。

## 新增 Skill

```powershell
python tools/new-skill.py my-skill --description "一句话说明能力与触发场景"
python tools/new-skill.py card-render --scope doubao --description "Render cards on Doubao."
```

脚手架会从 [`tools/template/SKILL.md`](tools/template/SKILL.md) 建出 `skills/<scope>/<name>/SKILL.md`。然后：

1. **写 `SKILL.md`**（英文、平台中立）。`name` 必须等于目录名；`description` 是唯一触发机制，把「做什么 + 何时用 + 何时不用」写清楚，正文不再写「何时使用」章节。
2. **放确定性逻辑**到 `scripts/`，只用 Python 标准库；配置模板 `config.example.json` 放在 Skill 根目录。
3. **写平台差异**到 `platforms/<agent-id>.appendix.md`，不要把平台工具名、交付语法写进正文。附录不能放运行必需文件：直装会删除 `platforms/`。
4. **登记平台差异字段**（按需）：`tools/agents.json` 的 `frontmatter` 支持 `$VERSION` 占位；`files` 可把 `platforms/` 里的文件映射到包内目标路径。
5. **校验并提交**：

```powershell
python tools/build.py
python tools/check.py
python -m pytest
```

## 语言与命名

- `skills/common/` 下的 Skill 正文与平台附录用英文；仓库文档、提交信息可中文。
- 文件名一律 ASCII，小写短横线，禁止空格与中文名；规则见 [`docs/naming.md`](docs/naming.md)。
- 一个 Skill 一个目录；frontmatter 只写 `name`、`description`、`license`（可选 `compatibility`），平台字段由 `tools/agents.json` / 构建注入。

## 直装与构建行为

两条投放路径必须同时成立：

- **直装**：复制源目录 → 追加 `platforms/<agent>.appendix.md` → 删除 `platforms/`。
- **构建**：复制到 `dist/<agent>/<skill>/` → 注入平台 frontmatter 与 `version` → 追加附录。

因此正文必须自足；只写在附录里的内容只会在直装和构建后出现，手工 `cp` 不会带上。

## 分支与合并

本仓库采用主干开发，`main` 是主干兼默认分支，所有变更通过短生命周期分支 + PR 进入：

1. 从最新 `main` 切分支：

```powershell
git switch main
git pull
git switch -c feat/<skill>-<要点>
```

2. 提交前跑 build、check、pytest、ruff（见上文）。
3. 推送并开 PR：`gh pr create`。
4. PR 需要 **1 个协作者批准**、6 项 CI 全部通过、分支为最新；用 **Squash** 合并以保持线性历史，合并后删除分支。
5. `dev` 已删除；历史提交仍保留在 `main` 历史中，新工作从 `main` 切分支。
6. 管理员可以绕过保护，但只用于紧急修复，并在 PR 描述里说明原因。

## 提交与发布

- 格式：`<type>(<scope>): <摘要>`，`type` 取 `feat/fix/refactor/docs/chore/test`；一次提交只做一件事。
- 版本：结构变更或新增 Skill → minor，修 bug → patch，破坏性改名 → major；同时更新 [`VERSION`](VERSION) 与 [`CHANGELOG.md`](CHANGELOG.md)。
- 发布：合并后在 `main` 上打 `v<VERSION>` tag，并按需从 CHANGELOG 生成 GitHub Release。
- 禁止 force push、改写已推送历史；不要提交 `config.json`、`dist/`、生成图片。

## 审阅清单

- [ ] `SKILL.md` 的 `name` 等于目录名，`description` 覆盖触发与不触发场景。
- [ ] 正文没有平台分支；平台差异在附录，运行必需文件不在 `platforms/`。
- [ ] 新增/修改的脚本有测试，`pytest` 与 `ruff` 通过。
- [ ] `build.py` 与 `check.py` 通过，`dist/` 未入库。
- [ ] 版本与 CHANGELOG 已更新；文件名 ASCII。
