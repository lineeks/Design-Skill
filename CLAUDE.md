# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库模型

这是设计类 Agent Skill 集合，不是应用。`skills/<scope>/<skill-name>/` 是唯一事实来源，每个目录**复制即用**，不构建也能装到任何平台。

- `skills/common/<skill>/` → 投放给所有平台；正文与平台附录用英文。
- `skills/<agent-id>/<skill>/`（`doubao` / `codex` / `claude` / `workbuddy`）→ 只投放给该平台，同名时**整包覆盖** common 版。
- `tools/agents.json` 驱动构建、安装与校验：`id`、`appendix`、`frontmatter`（额外字段，`$VERSION` 占位）、`files`（`platforms/` 内文件到包内的映射）、`install.windows` / `install.posix`、`defaultSkillIgnore`。
- [`VERSION`](VERSION) 是版本唯一来源；构建把它注入 frontmatter，`tools/agents.json` 不写版本号。

两条投放路径，改 Skill 时都要成立：

1. **直装**：`tools/install.ps1` / `tools/install.sh` 复制源目录 → 追加 `platforms/<agent>.appendix.md` 到 `SKILL.md` → 删除 `platforms/`。手工 `cp` 不会追加附录，所以正文必须自足，运行必需文件绝不能放 `platforms/`。
2. **增强构建**：`tools/build.py` 生成 `dist/<agent>/<skill>/`，注入平台 frontmatter 与 `version`、追加附录，再由 `tools/install.py` 安装。`dist/` 是生成物、git 忽略、永不手改。

## 常用命令

从仓库根执行；脚本用自身的 `__file__` 定位仓库，不依赖 cwd。

```powershell
# 直装（不构建）
.\tools\install.ps1 -Agent codex            # codex / claude / workbuddy / doubao / all
.\tools\install.ps1 -Agent all -DryRun
```

```bash
./tools/install.sh codex                    # codex / claude / workbuddy / all（豆包仅 Windows）
./tools/install.sh all --dry-run
```

```powershell
# 构建、校验、测试、安装
python tools/build.py
python tools/check.py                 # 只校验 dist/，必须先 build
python -m pytest
python -m ruff check tools tests
python tools/install.py --agents workbuddy --dry-run
python tools/install.py --agents codex --only-skill lineeks-gpt-image-2 --skip-build
```

```powershell
# 新 Skill 脚手架
python tools/new-skill.py my-skill --description "What it does and when to use it."
```

```powershell
# 试跑出图脚本
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<输出目录>/prompts/x.txt" --output "<输出目录>/x.png" --size 1024x1024
python "<skill_dir>/scripts/generate_image.py" --diagnose
```

测试依赖 pytest 与 ruff，仓库根目录的 `.venv/` 已被忽略：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install pytest ruff
```

## 工具链结构

- `tools/_lib.py`：注册表读取、逐行 frontmatter 解析/序列化、`$VERSION` 解析、scope 遍历（common 先行）、名称/description 校验、密钥正则。build/check/install/new-skill 都导入它，不要另写解析器。
- `tools/build.py`：`build_skill()` 整目录复制（跳过 `defaultSkillIgnore`）→ 重写 `SKILL.md` → 拷贝 `files` 映射；平台包会 `rmtree` 覆盖先建的 common 包。
- `tools/check.py`：校验源目录（名称规则、ASCII 文件名、未知附录、提交了 `config.json`、疑似密钥）与 `dist/`（版本、平台字段、附录首行是否出现在 `SKILL.md`、映射文件、密钥）。它只看 `dist/` 产物，所以先 build。
- `tools/install.py`：默认先 build，再按 `tools/agents.json` 的 `install` 路径复制 `dist/` 包；`tools/install.ps1` / `tools/install.sh` 是直装入口，`tools/template/SKILL.md` 是新 Skill 模板。
- `tests/`：frontmatter/名称/密钥、构建顺序与覆盖、出图脚本的纯函数。CI 在 Ubuntu + Windows、Python 3.10/3.13 上跑 build、check、pytest、ruff，并用假 HOME/USERPROFILE 冒烟测试两个安装脚本。

`check.py` 的密钥检查是显式正则（`sk-…`、`Bearer …`、非空 `api_key` 字面量），占位文案 `YOUR_API_KEY` 会被跳过；不要再依赖中文占位句。

## Skill 约定

- `SKILL.md` frontmatter：`name` + `description` + `license`（可选 `compatibility`）；平台字段由 `tools/agents.json` 注入，不手写。
- `description` 是唯一触发机制，把“何时使用 / 何时不用”写进去；正文不再写触发章节。
- 正文保持平台无关（英文），不出现某平台的工具名、交付语法、安装路径；差异写 `platforms/<agent-id>.appendix.md`。
- 确定性逻辑放 `scripts/`，只用 Python 标准库；`config.example.json` 放 Skill 根目录，`config.json` 由用户本地生成。
- 出图脚本输出契约：成功时 stdout 末行 `preview_path=<绝对路径>`；Windows 上提示词优先走 `--prompt-file`。豆包的卡片交付由附录强制。
- 正文与脚本里不出现真实密钥；`config.json`、`dist/`、`outputs/`、`prompts/` 均在 `.gitignore`。

## 文档地图

| 文件 | 作用 |
| --- | --- |
| `README.md` | 落地页：介绍、快速安装 Prompt、Skill 列表 |
| `docs/install.md` | 安装唯一来源（直装 / Agent / 增强构建 / 卸载 / 排错） |
| `docs/skills/<skill>.md` | Skill 详情 + 分平台安装 Prompt 与手动命令 |
| `docs/platforms.md` | 平台目录与交付差异（原 `docs/agents.md`，已改名避免与 `AGENTS.md` 混淆） |
| `docs/naming.md` | 目录/文件/分支/提交/版本规范 |
| `CONTRIBUTING.md` | 新增 Skill、测试、提交与审阅清单 |
| `AGENTS.md` | 机器可读的安装与约定摘要 |
| `CHANGELOG.md` | 版本变更记录 |

## 改动的落点

| 想做的事 | 改哪里 |
| --- | --- |
| 改 Skill 行为/文案 | `skills/common/<skill>/SKILL.md`（英文）；正文自足 |
| 改平台差异 | `skills/common/<skill>/platforms/<agent>.appendix.md` |
| 改出图逻辑 | `skills/common/lineeks-gpt-image-2/scripts/generate_image.py`（只有一份），同步更新测试 |
| 加平台 | `tools/agents.json` + 两个安装脚本 + `docs/platforms.md` + CI 冒烟断言 |
| 加新 Skill | `python tools/new-skill.py`，或照 `tools/template/SKILL.md` 建目录 |
| 发版 | 改 `VERSION` 与 `CHANGELOG.md`，在 `main` 打 `v<VERSION>` tag |

## 命名与提交

以 [`docs/naming.md`](docs/naming.md) 为准，关键点：

- 目录名 `<领域>-<功能>`，小写 ASCII 短横线，必须等于 frontmatter `name`；文件名一律 ASCII，禁止空格、中文名、日期戳。
- 分支：主干开发，`main` 是默认主干；从 `main` 切 `feat/*`、`fix/*` 短分支，经 PR 合并（1 个协作者批准 + 6 项 CI 全绿 + 线性历史）。`dev` 已删除，历史提交保留在 `main` 中。发布在 `main` 上打 `v<VERSION>` tag；禁止 force push、改写已推送历史。
- 提交：`<type>(<scope>): <摘要>`，一次提交只做一件事，改目录与改内容分开提交。
