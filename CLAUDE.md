# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库模型

这是设计类 Agent Skill 集合，不是应用。`skills/<scope>/<skill-name>/` 是唯一事实来源，每个目录**复制即用**，不构建也能装到任何平台。

- `skills/common/<skill>/` → 投放给所有平台
- `skills/<agent-id>/<skill>/`（`doubao` / `codex` / `claude` / `workbuddy`）→ 只投放给该平台
- 投放顺序固定：**先 common，后平台专属**。平台专属的同名 Skill 整包覆盖 common 版（不是合并）。
- `agents.json` 是平台注册表，驱动构建、安装与校验：`id`、`appendix`、`frontmatter`（额外字段）、`files`（`platforms/` 内文件到包内的映射）、`install.windows` / `install.posix`、`defaultSkillIgnore`。

两条投放路径，改 Skill 时都要成立：

1. **直装（默认）**：`install.ps1` / `install.sh` 按 scope 原样复制源目录，并**删掉 `platforms/`**。因此运行必需的文件绝不能放在 `platforms/`，`SKILL.md` 正文必须自足、平台无关。
2. **增强构建（可选）**：`tools/build.py` 生成 `dist/<agent>/<skill>/`，把平台附录拼到正文末尾并注入平台 frontmatter 字段，再由 `tools/install.py` 安装。`dist/` 是生成物、git 忽略、永不手改。

同一套规则在三处文档里同步维护：`README.md`、`AGENTS.md`、`docs/`。改约定时一起改，提交历史也是这么做的。

## 常用命令

从仓库根执行；脚本用自身的 `__file__` 定位仓库，不依赖 cwd。

```powershell
# 直装（不构建）
.\install.ps1 -Agent codex            # codex / claude / workbuddy / doubao / all
.\install.ps1 -Agent all -DryRun
```

```bash
./install.sh codex                    # codex / claude / workbuddy / all（豆包路径仅 Windows，用 install.ps1）
./install.sh all --dry-run
```

```powershell
# 增强构建 + 校验 + 安装
python tools/build.py                 # -> dist/<agent>/<skill>/
python tools/check.py                 # 只校验 dist/，必须先 build
python tools/install.py --agents workbuddy --dry-run
python tools/install.py --agents codex --only-skill lineeks-gpt-image-2 --skip-build
```

```powershell
# 在 Skill 目录内试跑出图脚本
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<输出目录>/prompts/x.txt" --output "<输出目录>/x.png" --size 1024x1024
python "<skill_dir>/scripts/generate_image.py" --diagnose
```

没有单元测试框架；`tools/check.py` 就是唯一的自动校验（内置 frontmatter 有 name/description 且 name == 目录名、平台扩展字段齐全、附录已拼接、映射文件存在、未携带 `config.json`、疑似硬编码 key）。它只看 `dist/`，所以改完 `skills/` 必须先 `build` 再 `check`。

注意 `check.py` 的 key 检查是个字符串启发式：`SKILL.md` 里同时出现 `api_key` 和 `YOUR_API`、且不含占位文案 `在这里填令牌` 时会报错。改正文里的配置示例块时保留那句占位文案，否则校验会误报。

## 构建管线要点

- `build.py` 的 frontmatter 解析是**逐行 `key: value`**，不支持嵌套/多行 YAML；输出时所有值加双引号。`SKILL.md` 的 frontmatter 保持一个字段一行，别写缩进续行。
- 每个包由「整目录复制（跳过 `defaultSkillIgnore`）→ 重写 `SKILL.md`（注入 `frontmatter` 额外字段 + 追加 `platforms/<appendix>`）→ 拷贝 `files` 映射」组成。同平台先建 common 包，再被平台专属包 `rmtree` 重建覆盖。
- `check.py` 判定“该包是否应有附录”时按来源选目录：存在 `skills/<agent>/<skill>/` 就用它，否则用 `skills/common/<skill>/`。平台专属副本若自己没有 `platforms/`，就不会期望附录——这正是豆包当前的形态：豆包专属 `SKILL.md` 内联了平台交付规则，没有 appendix。
- 由此带来的现状：`skills/doubao/lineeks-gpt-image-2/` 完整复制了 common 版的 `scripts/generate_image.py` 与 `config.example.json`（当前两者逐字节相同）。改出图脚本必须同步两份；`docs/naming.md` 明确把「common 与平台目录内容分叉」视为维护债，长期应收敛到 `platforms/<agent>.appendix.md`。

## Skill 约定

- `SKILL.md` frontmatter 只有 `name` + `description`（平台扩展字段由 `agents.json` 注入，不手写进源文件）；`description` 是唯一触发机制，把“何时使用 / 何时不用”写进去，正文不再写触发章节。
- 正文保持平台无关：不出现某平台的工具名、交付语法、安装路径；差异写 `platforms/<agent-id>.appendix.md`，正文控制在 500 行内。
- 确定性逻辑放 `scripts/`，只用 Python 标准库，`<skill_dir>` 旁放 `config.example.json`，`config.json` 由用户本地生成。
- 出图脚本的输出契约：成功时 stdout 末行 `preview_path=<绝对路径>`；Windows 上提示词优先走 `--prompt-file`（中文经命令行易被转码）。交付方式按平台自适应，豆包固定 `<RichMediaCard>{"refs":[...]}</RichMediaCard>`，不要用 `present_files`。
- 正文与脚本里不出现真实密钥；`config.json`、`dist/`、`outputs/`、`prompts/` 均在 `.gitignore`。

## 命名与提交

以 [`docs/naming.md`](docs/naming.md) 为准，关键点：

- 目录名 `<领域>-<功能>`，小写 ASCII 短横线，且必须等于 frontmatter `name`；文件名一律 ASCII（正文可中文），禁止空格、中文名、日期戳。
- 分支：`dev` 日常开发，`main` 只接受 `dev` 快进合并并打 `v<major>.<minor>.<patch>` tag；禁止 force push、改写已推送历史。
- 提交：`<type>(<scope>): <摘要>`，`type` 取 `feat/fix/refactor/docs/chore/test`，一次提交只做一件事，改目录与改内容分开提交。
- 版本推进：新增 Skill 或结构变更 → minor，修 bug → patch，破坏性改名 → major。

## 改动的落点

| 想做的事 | 改哪里 |
| --- | --- |
| 改 Skill 行为/文案 | `skills/<scope>/<skill>/SKILL.md`；若该 Skill 有平台专属副本，同步检查副本 |
| 改出图逻辑 | common 与 doubao 两份 `scripts/generate_image.py` 一起改 |
| 加平台差异 | `skills/<scope>/<skill>/platforms/<agent>.appendix.md` |
| 加平台 | `agents.json` 加一条（`id`/`appendix`/`frontmatter`/`files`/`install`），需要时补 appendix |
| 加新 Skill | 按 `docs/adding-a-skill.md`：建目录 → 写平台中立 `SKILL.md` → 按需 appendix → `build` + `check` |
