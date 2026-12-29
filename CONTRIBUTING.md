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
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

`check.py` 校验 `skills/` 源目录，并检查 `README.md`、`README-EN.md`、`agent-install.md` 与 `docs/skills/<name>.md` 是否和 `skills/` 保持同步；没有构建步骤，也不提供安装脚本。

## Skill 目录

所有 Skill 直接放在 `skills/<skill-name>/`，没有 `common/` 或平台 scope：

```
skills/<skill-name>/
  SKILL.md              # 英文，标准 frontmatter
  scripts/              # 确定性逻辑，只用标准库
  references/           # 可选，按需加载的文档
  assets/               # 可选，模板与静态资源
  config.example.json   # 可选，配置模板
```

平台差异写进正文的自适应说明，不要建 `platforms/`、`agents/` 或平台副本。运行必需文件必须直接放在 Skill 内，由 Agent 复制整个目录完成安装。

## Skill 文档结构

`SKILL.md` 是索引，不是长文手册：控制在 200 行以内，长表格、schema、提示词库和检查清单放进 `references/` 按需读取。

- 每个 `SKILL.md` 必须有 `## Capability tiers` 表格，写清三档：纯标准库/纯指令必达（Core）、有宿主工具或 API 时增强（Enhanced）、缺能力时如何如实降级或报阻塞（Fallback）。不要把能做的和做不到的混在一段话里。
- 有 `references/` 时必须有 `## References` 表格，写清「何时读 + 覆盖什么」；表里和正文提到的 `references/<file>` 必须真实存在，`references/` 下的每个文件也必须在 `SKILL.md` 里被提到，不能留孤儿文档。
- 这两条以及 200 行上限由 `tools/check.py` 强制校验；模板见 [`tools/template/SKILL.md`](tools/template/SKILL.md)。

入口文档同样由 `check.py` 校验：每个 Skill 必须出现在 `README.md`、`README-EN.md`、`agent-install.md` 中，并且有对应的 `docs/skills/<name>.md`（其中链接到 `skills/<name>/SKILL.md`）；反向也会检查过期条目和死链。

## 新增 Skill

```powershell
python tools/new-skill.py my-skill --description "What it does and when to use it."
```

脚手架会从 [`tools/template/SKILL.md`](tools/template/SKILL.md) 建出 `skills/<name>/SKILL.md`。然后：

1. **写 `SKILL.md`**（英文、平台中立）。`name` 必须等于目录名；`description` 是唯一触发机制，把「做什么 + 何时用 + 何时不用」写清楚；按上面的文档结构补齐 `## Capability tiers` 和 `## References`。
2. **放确定性逻辑**到 `scripts/`，只用 Python 标准库；配置模板 `config.example.json` 放在 Skill 根目录。
3. **交付方式自适应**：正文按平台能力给出优先级（富媒体卡片 → 附件/图片块 → 本地预览 → 绝对路径），不要写平台分支或平台工具名。
4. **更新入口**：在 `README.md`、`README-EN.md`、`agent-install.md` 中加入新 Skill，并新增 `docs/skills/<name>.md`；漏改会被 `check.py` 拦下。
5. **校验并提交**：跑 check、pytest、ruff；文件名保持 ASCII。

## 语言与命名

- 所有 Skill 正文、frontmatter、脚本、脚本注释与错误信息用英文。
- 仓库文档可用中文或英文；README 保持中英文两版。
- 提交信息、PR 标题/描述与代码注释用英文。
- 文件名一律 ASCII，小写短横线，禁止空格与中文名；规则见 [`docs/naming.md`](docs/naming.md)。
- 一个 Skill 一个目录；frontmatter 只写 `name`、`description`、可选 `license` / `compatibility` / `metadata` / `allowed-tools`。

## 安装行为

安装是 Agent 做目录复制，不是脚本执行：

- 读取根目录 `agent-install.md` 中的 Skill 名与目录。
- 复制 `skills/<name>/` 到目标平台目录。
- 不追加附录、不改写 `SKILL.md`、不生成 `dist/`。
- 不复制本地 `config.json`，避免把密钥或旧结构带到安装目录。

## 分支与合并

本仓库采用主干开发，`main` 是主干兼默认分支，所有变更通过短生命周期分支 + PR 进入：

1. 从最新 `main` 切分支：

```powershell
git switch main
git pull
git switch -c feat/<skill>-<topic>
```

2. 提交前跑 check、pytest、ruff（见上文）。
3. 推送并开 PR：`gh pr create`。
4. PR 需要 **1 个协作者批准**、CI 全部通过、分支为最新；用 **Squash** 合并以保持线性历史，合并后删除分支。
5. `dev` 已删除；历史提交仍保留在 `main` 历史中，新工作从 `main` 切分支。
6. 管理员可以绕过保护，但只用于紧急修复，并在 PR 描述里说明原因。

## 提交与发布

- 格式：`<type>(<scope>): <summary>`，英文摘要；`type` 取 `feat/fix/refactor/docs/chore/test`；一次提交只做一件事。
- 版本：结构变更或新增 Skill → minor，修 bug → patch，破坏性改名 → major；同时更新 [`VERSION`](VERSION) 与 [`CHANGELOG.md`](CHANGELOG.md)。
- 发布：合并后在 `main` 上打 `v<VERSION>` tag，并按需从 CHANGELOG 生成 GitHub Release。
- 禁止 force push、改写已推送历史；不要提交 `config.json` 或生成图片。

## 审阅清单

- [ ] `SKILL.md` 的 `name` 等于目录名，`description` 覆盖触发与不触发场景。
- [ ] `SKILL.md` 不超过 200 行，含 `## Capability tiers`；有 `references/` 时含 `## References` 且没有遗漏或孤儿文件。
- [ ] Skill 全部英文、平台中立；没有 `platforms/`、`agents/` 或平台分支。
- [ ] 新增/修改的脚本有测试，`pytest` 与 `ruff` 通过。
- [ ] `python tools/check.py` 通过；没有提交 `config.json`。
- [ ] README、README-EN、`agent-install.md` 与 `docs/skills/<name>.md` 已同步。
- [ ] 版本与 CHANGELOG 已更新；文件名 ASCII。
- [ ] 提交信息与 PR 描述为英文。
