# Lineeks Design Skill

设计类 Skill 集合仓库：一份源文件，分发到多个 Agent 平台（豆包、Codex、Claude Code、WorkBuddy）。

```
Lineeks-Design-Skill/
├── README.md
├── agents.json                    # 平台注册表：frontmatter 扩展、文件映射、安装路径
├── skills/                        # 每个 Skill 一个目录，平台中立的唯一源
│   └── lineeks-gpt-image-2/
│       ├── SKILL.md               # 正文（平台无关）
│       ├── config.example.json
│       ├── scripts/
│       │   └── generate_image.py
│       └── platforms/             # 平台差异化片段，只在构建时拼接
│           ├── doubao.appendix.md
│           ├── codex.appendix.md
│           ├── codex.openai.yaml
│           ├── claude.appendix.md
│           └── workbuddy.appendix.md
├── tools/
│   ├── build.py                   # 生成 dist/<agent>/<skill>/
│   ├── install.py                 # 构建并安装到本机各 Agent 目录
│   └── check.py                   # 校验产物：frontmatter、附录、文件映射、无密钥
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

| 平台 | 产物 | 本机安装目录 | 适配要点 |
| --- | --- | --- | --- |
| 豆包 Doubao Work | `dist/doubao/<skill>/` | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills` | 中文触发描述；图片用富媒体卡片交付 |
| OpenAI Codex | `dist/codex/<skill>/` | `~/.codex/skills` | 附 `agents/openai.yaml`；`preview_path` 交给预览 |
| Claude Code | `dist/claude/<skill>/` | `~/.claude/skills` | 仅 `SKILL.md` + 资源；靠 description 触发 |
| WorkBuddy | `dist/workbuddy/<skill>/` | `~/.workbuddy/skills` | frontmatter 加 `version`/`origin`/`display_name`/双语描述/`visibility` |

新增平台只需在 `agents.json` 里加一条：`id`、`label`、`appendix`、`frontmatter`、`files`、`install`，再补一个 `platforms/<id>.appendix.md`。

## 用法

```powershell
# 生成各平台产物
python tools/build.py

# 构建 + 安装到本机所有已知 Agent
python tools/install.py

# 只装某几个平台，或先看会动哪些目录
python tools/install.py --agents codex,doubao
python tools/install.py --dry-run

# 校验产物
python tools/check.py
```

## Skill 使用（以 lineeks-gpt-image-2 为例）

在 Skill 目录内放 `config.json`（复制 `config.example.json`），填 `base_url` 与 `api_key`，然后：

```powershell
python scripts\generate_image.py --prompt-file "prompts\glass-cup.txt" --output "outputs\glass-cup.png" --size 1024x1024
python scripts\generate_image.py --diagnose
```

`config.json` 在 `agents.json` 的忽略规则里，构建时不进 `dist/`，也不进版本库。

## 贡献约定

- 文件名一律 ASCII；正文可以中文。
- 单个 Skill 的通用逻辑只写在 `skills/<skill>/SKILL.md`，平台差异只写进 `platforms/*.appendix.md`，不要在正文里按平台分支。
- 提交前跑一次 `python tools/check.py`。
- 分支：`dev` 日常开发，`main` 阶段发布并打 tag；改动拆分提交，不 force push。

## 版本

- `v0.1.0`：单 Skill、单平台（豆包）
- `v0.2.0`：仓库改为 `skills/` + `platforms/` 多平台结构，加入构建与安装工具
