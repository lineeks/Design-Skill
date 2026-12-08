# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库模型

这是设计类 Agent Skills 集合，不是应用，遵循通用 Agent Skills 标准。`skills/<skill-name>/` 是唯一事实来源，每个目录**复制即用**，没有构建步骤、平台 scope、平台副本或平台附录。

- `skills/<skill-name>/` 直接投放给所有兼容客户端；Skill 正文、脚本与注释全部用英文。
- 没有 `skills/common/`、`skills/<agent-id>/`、`platforms/`，也没有 `tools/agents.json`、`build.py`、`install.py` 或 `dist/`。
- [`VERSION`](VERSION) 是版本唯一来源，只用于发布；不写进 Skill frontmatter，也没有构建注入。
- 安装就是目录复制：`tools/install.ps1` / `tools/install.sh` 把 `skills/<name>/` 原样复制到目标平台目录，复制后清掉本地 `config.json`、`platforms/` 与 `__pycache__/`。

## 常用命令

从仓库根执行；脚本用自身的 `__file__` 定位仓库，不依赖 cwd。

```powershell
# 安装（纯复制）
.\tools\install.ps1 -Agent codex            # codex / claude / workbuddy / doubao / all
.\tools\install.ps1 -Agent all -DryRun
```

```bash
./tools/install.sh codex                    # codex / claude / workbuddy / all（豆包仅 Windows）
./tools/install.sh all --dry-run
```

```powershell
# 校验、测试
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

```powershell
# 新 Skill 脚手架
python tools/new-skill.py my-skill --description "What it does and when to use it."
```

```powershell
# 试跑出图脚本（OpenAI 官方 Images API）
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<输出目录>/prompts/x.txt" --output "<输出目录>/x.png" --size 1024x1024
python "<skill_dir>/scripts/generate_image.py" --diagnose
```

测试依赖 pytest 与 ruff，仓库根目录的 `.venv/` 已被忽略：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install pytest ruff
```

## 工具链结构

- `tools/_lib.py`：逐行 frontmatter 解析/序列化、顶层字段校验、名称/description 校验、`VERSION` 读取、密钥正则。`check.py` 与 `new-skill.py` 都导入它，不要另写解析器。
- `tools/check.py`：只校验 `skills/` 源目录——frontmatter/名称规则、仅标准字段、ASCII 文件名、`SKILL.md` 行数、提交了 `config.json`、遗留 `platforms/` / `agents/`、疑似密钥。没有 `dist/`，也不需要先 build。
- `tools/new-skill.py`：从 `tools/template/SKILL.md` 生成 `skills/<name>/SKILL.md`，不再接受 `--scope`。
- `tools/install.ps1` / `tools/install.sh`：按平台目录纯复制 `skills/*/`，不追加附录、不改写 `SKILL.md`。
- `tests/`：frontmatter/名称/密钥、`iter_skills`、出图脚本纯函数与官方 API 默认值。CI 在 Ubuntu + Windows、Python 3.10/3.13 上跑 check、pytest、ruff，并用假 HOME/USERPROFILE 冒烟测试两个安装脚本。

`check.py` 的密钥检查是显式正则（`sk-…`、`Bearer …`、非空 `api_key` 字面量），占位文案 `YOUR_API_KEY` 会被跳过；不要再依赖中文占位句。

## Skill 约定

- `SKILL.md` frontmatter：`name` + `description` + 可选 `license`、`compatibility`、`metadata`、`allowed-tools`；不写平台字段，`name` 必须等于目录名。
- `description` 是唯一触发机制，把“何时使用 / 何时不用”写进去；正文不再写触发章节。
- 正文用英文、保持平台中立；不出现某平台工具名或安装路径。交付方式在正文中按平台能力自适应（富媒体卡片 → 附件/图片块 → 本地预览 → 绝对路径），回复语言跟随用户。
- 确定性逻辑放 `scripts/`，只用 Python 标准库；`config.example.json` 放 Skill 根目录，`config.json` 由用户本地生成。
- 出图 Skill 使用 OpenAI 官方接口 `https://api.openai.com/v1/images/generations`；密钥来自 `config.json` 的 `api_key` 或环境变量 `OPENAI_API_KEY`。成功时 stdout 末行 `preview_path=<绝对路径>`；Windows 上提示词优先走 `--prompt-file`。
- 正文与脚本里不出现真实密钥；`config.json`、`outputs/`、`prompts/` 均在 `.gitignore`。

## 文档地图

| 文件 | 作用 |
| --- | --- |
| `README.md` / `README-EN.md` | 中英文落地页：介绍、快速安装 Prompt、Skill 列表 |
| `docs/install.md` | 安装唯一来源（脚本 / Agent / 手工复制 / 卸载 / 排错） |
| `docs/skills/<skill>.md` | Skill 详情 + 分平台安装 Prompt 与手动命令 |
| `docs/platforms.md` | 平台安装目录与客户端差异（不承载 Skill 内容分支） |
| `docs/naming.md` | 目录/文件/分支/提交/版本规范 |
| `CONTRIBUTING.md` | 新增 Skill、测试、提交与审阅清单 |
| `AGENTS.md` | 机器可读的安装与约定摘要 |
| `CHANGELOG.md` | 版本变更记录 |

## 改动的落点

| 想做的事 | 改哪里 |
| --- | --- |
| 改 Skill 行为/文案 | `skills/<skill>/SKILL.md`（英文）；正文自足 |
| 改出图逻辑 | `skills/lineeks-gpt-image-2/scripts/generate_image.py`（只有一份），同步更新测试 |
| 加平台 | 两个安装脚本的目标表 + `docs/platforms.md` + CI 冒烟断言 |
| 加新 Skill | `python tools/new-skill.py`，或照 `tools/template/SKILL.md` 建 `skills/<name>/` |
| 发版 | 改 `VERSION` 与 `CHANGELOG.md`，在 `main` 打 `v<VERSION>` tag |

## 命名与提交

以 [`docs/naming.md`](docs/naming.md) 为准，关键点：

- 目录名 `<领域>-<功能>`，小写 ASCII 短横线，必须等于 frontmatter `name`；文件名一律 ASCII，禁止空格、中文名、日期戳。
- 分支：主干开发，`main` 是默认主干；从 `main` 切 `feat/*`、`fix/*` 短分支，经 PR 合并（1 个协作者批准 + 6 项 CI 全绿 + 线性历史）。`dev` 已删除，历史提交保留在 `main` 中。发布在 `main` 上打 `v<VERSION>` tag；禁止 force push、改写已推送历史。
- 提交：`<type>(<scope>): <summary>`，一次提交只做一件事。提交信息、PR 标题/描述与代码注释一律英文。
