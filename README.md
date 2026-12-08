# Lineeks Design Skill

设计类 Skill 集合：`skills/` 下的每个目录都是**开箱即用**的成品 Skill，任何支持 Agent Skills 的平台（豆包、Codex、Claude Code、WorkBuddy）复制过去就能用，不需要构建。

```
Lineeks-Design-Skill/
├── README.md
├── AGENTS.md                      # 给 Agent 读的安装说明（机器可读）
├── install.ps1 / install.sh       # 一行安装到本机各平台
├── agents.json                    # 平台注册表（增强构建用：扩展字段、附录、安装路径）
├── skills/
│   └── lineeks-gpt-image-2/
│       ├── SKILL.md               # 平台中立正文 + 自适应交付说明
│       ├── agents/openai.yaml     # Codex 元数据（其他平台忽略即可）
│       ├── config.example.json
│       ├── scripts/
│       │   └── generate_image.py
│       └── platforms/             # 可选：仅增强构建时拼接到正文
│           ├── doubao.appendix.md
│           ├── codex.appendix.md
│           ├── claude.appendix.md
│           └── workbuddy.appendix.md
├── tools/                         # 可选增强构建
│   ├── build.py                   # 生成 dist/<agent>/<skill>/
│   ├── install.py                 # 构建并安装（含 WorkBuddy 扩展字段）
│   └── check.py                   # 校验产物
├── docs/
│   ├── agents.md                  # 各平台目录约定与差异
│   └── adding-a-skill.md          # 新增设计 Skill 的步骤
└── dist/                          # 构建产物，不入库
```

## 现有 Skill

| Skill | 说明 |
| --- | --- |
| `lineeks-gpt-image-2` | 通过 OpenAI 兼容网关用 gpt-image-2 系列模型出图，本地脚本落盘，支持代理回退与诊断 |

## 平台支持

`skills/` 下的目录本身就是各平台可直接使用的形态，**无需构建**。差别的只是各平台目录位置与少量展示习惯。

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

手工等价（把 `skills/*` 复制到目标目录即可）：

```bash
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git /tmp/lds
cp -R /tmp/lds/skills/* ~/.claude/skills/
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
- 通用逻辑只写在 `skills/<skill>/SKILL.md`，正文里不按平台分支；平台专属内容放 `platforms/<agent>.appendix.md`，仅增强构建时拼接。
- 源目录必须保持"直接可用"：新增依赖时确认复制到各平台目录后仍能跑，不能依赖构建步骤。
- 提交前跑一次 `python tools/check.py`（会同时校验增强产物）。
- 分支：`dev` 日常开发，`main` 阶段发布并打 tag；改动拆分提交，不 force push。

## 版本

- `v0.1.0`：单 Skill、单平台（豆包）
- `v0.2.0`：改为 `skills/` + `platforms/` 多平台结构，加入构建与安装工具
- `v0.3.0`：源目录改为跨平台直接可用（`agents/openai.yaml` 内置、交付方式自适应），新增 `install.ps1` / `install.sh` 与 `AGENTS.md`，构建降级为可选增强
