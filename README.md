# Lineeks Design Skill

设计类 Skill 集合。`skills/` 下分两层：`common/` 是全平台通用，`doubao/`、`codex/`、`claude/`、`workbuddy/` 是平台专属。每个 Skill 目录本身**开箱即用**，复制过去就能用，不需要构建。

```
Lineeks-Design-Skill/
├── README.md
├── AGENTS.md                      # 给 Agent 读的安装说明（机器可读）
├── install.ps1 / install.sh       # 一行安装，按 scope 自动投放
├── agents.json                    # 平台注册表（增强构建用：扩展字段、附录、安装路径）
├── skills/
│   ├── common/                    # 装到所有平台
│   │   └── lineeks-gpt-image-2/
│   │       ├── SKILL.md           # 平台中立正文 + 自适应交付说明
│   │       ├── agents/openai.yaml # Codex 元数据（其他平台忽略即可）
│   │       ├── config.example.json
│   │       ├── scripts/
│   │       │   └── generate_image.py
│   │       └── platforms/         # 可选：仅增强构建时拼接到正文
│   │           ├── doubao.appendix.md
│   │           ├── codex.appendix.md
│   │           ├── claude.appendix.md
│   │           └── workbuddy.appendix.md
│   ├── doubao/                    # 只装豆包的 Skill（按需新增）
│   ├── codex/                     # 只装 Codex 的 Skill
│   ├── claude/                    # 只装 Claude Code 的 Skill
│   └── workbuddy/                 # 只装 WorkBuddy 的 Skill
├── tools/                         # 可选增强构建
│   ├── build.py                   # 生成 dist/<agent>/<skill>/
│   ├── install.py                 # 构建并安装（含 WorkBuddy 扩展字段）
│   └── check.py                   # 校验产物
├── docs/
│   ├── naming.md                  # 命名规范（目录/文件/分支/提交）
│   ├── agents.md                  # 各平台目录约定与差异
│   └── adding-a-skill.md          # 新增设计 Skill 的步骤
└── dist/                          # 构建产物，不入库
```

## 现有 Skill

| Skill | scope | 说明 |
| --- | --- | --- |
| `lineeks-gpt-image-2` | `common` + `doubao` | 通过 OpenAI 兼容网关用 gpt-image-2 系列模型出图。`common` 版给 Codex / Claude Code / WorkBuddy；`skills/doubao/` 下的豆包专属版覆盖 `common`，固定卡片交付 |

命名与覆盖规则见 [`docs/naming.md`](docs/naming.md)：`common` 先装，平台专属同名 Skill 覆盖它。

## 平台支持

| 平台 | 安装目录 | 说明 |
| --- | --- | --- |
| 豆包 Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills` | 中文 description 触发；图片走富媒体卡片 |
| OpenAI Codex | `~/.codex/skills` | 源目录自带 `agents/openai.yaml` |
| Claude Code | `~/.claude/skills` | 仅需 `SKILL.md` + 资源 |
| WorkBuddy | `~/.workbuddy/skills` | 直接可用；要补齐扩展元数据时走增强构建 |

## 安装

**方式一：一行安装（推荐，不构建）**

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
.\install.ps1 -Agent codex        # codex / claude / workbuddy / doubao / all
.\install.ps1 -Agent all -DryRun  # 先看会动哪些目录
```

```bash
./install.sh all --dry-run        # macOS / Linux，豆包在 Windows 上用 install.ps1
```

手工等价（复制 `skills/common/*`，平台专属的再从 `skills/<agent>/*` 补）：

```bash
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git /tmp/lds
cp -R /tmp/lds/skills/common/* ~/.claude/skills/
```

**方式二：增强构建（需要平台扩展字段时）**

WorkBuddy 的 `version`/`origin`/`display_name`/双语描述，或想给 `SKILL.md` 追加平台附录时用：

```powershell
python tools/build.py          # -> dist/<agent>/<skill>/
python tools/check.py
python tools/install.py --agents workbuddy
```

`dist/` 是生成物，git 忽略，永不手改；改 `skills/` 再重建。

新增平台：在 `agents.json` 加一条（`id`、`label`、`appendix`、`frontmatter`、`install`），需要差异就补 `platforms/<id>.appendix.md`。

## Skill 使用（以 lineeks-gpt-image-2 为例）

在 Skill 目录内放 `config.json`（复制 `config.example.json`），填 `base_url` 与 `api_key`，然后：

```powershell
python scripts\generate_image.py --prompt-file "prompts\glass-cup.txt" --output "outputs\glass-cup.png" --size 1024x1024
python scripts\generate_image.py --diagnose
```

`config.json` 不进构建产物，也不进版本库。

## 贡献约定

- 文件名一律 ASCII；正文可以中文。
- `skills/common/<skill>/` 只放全平台都能跑的 Skill；只有确定单一平台可用的才放 `skills/<agent-id>/`。
- 通用逻辑只写在 `SKILL.md`，正文里不按平台分支；平台说明放 `platforms/<agent>.appendix.md`，仅增强构建时拼接，且不能放运行必需文件。
- 源目录必须保持"直接可用"：新增依赖时确认复制到平台目录后仍能跑。
- 提交前跑一次 `python tools/check.py`（会同时校验增强产物）。
- 分支：`dev` 日常开发，`main` 阶段发布并打 tag；改动拆分提交，不 force push。

## 版本

- `v0.1.0`：单 Skill、单平台（豆包）
- `v0.2.0`：改为 `skills/` + `platforms/` 多平台结构，加入构建与安装工具
- `v0.3.0`：源目录改为跨平台直接可用（`agents/openai.yaml` 内置、交付方式自适应），新增 `install.ps1` / `install.sh` 与 `AGENTS.md`，构建降级为可选增强
- `v0.4.0`：`skills/` 按投放范围分区，`common/` 全平台、`<agent-id>/` 平台专属，安装脚本按 scope 自动过滤
- `v0.5.0`：新增 `docs/naming.md` 命名规范；落地豆包专属版本并固定 `common` 先行、平台专属覆盖的顺序
