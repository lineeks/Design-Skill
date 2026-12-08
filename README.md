# Lineeks Design Skill

设计类 Agent Skill 集合。每个 Skill 目录**复制即用**，不需要构建；`common` 投放给所有平台，平台专属目录只给对应平台。

[![CI](https://github.com/lineeks/Lineeks-Design-Skill/actions/workflows/ci.yml/badge.svg)](https://github.com/lineeks/Lineeks-Design-Skill/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

## 快速安装

把下面整段发给你正在用的 Agent，它会自己判断平台（或先来问你）并安装：

```text
把 Lineeks Design Skill 安装到我的平台。
1. git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
2. 判断我当前的平台：Codex / Claude Code / WorkBuddy / 豆包（Doubao Work）。不确定就先问我。
3. 进入仓库后执行：
   - Windows：.\install.ps1 -Agent <platform>
   - macOS / Linux：./install.sh <platform>（豆包只支持 Windows）
   <platform> 可选 codex / claude / workbuddy / doubao / all。
4. 安装完成后告诉我安装路径，并提醒我复制 config.example.json 为 config.json 填好网关地址与密钥。
```

人工安装，先看会动哪些目录：

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
.\install.ps1 -Agent all -DryRun
.\install.ps1 -Agent claude
```

```bash
# macOS / Linux
./install.sh claude
```

安装脚本会按 scope 投放，并把 `platforms/<agent>.appendix.md` 追加到已安装的 `SKILL.md`。更多方式（只装某个 Skill、增强构建、卸载）见 [安装说明](docs/install.md)。

## Skills

| Skill | 投放 | 能力 | 详情 |
| --- | --- | --- | --- |
| `lineeks-gpt-image-2` | `common`（全平台） | 通过 OpenAI 兼容网关调用 gpt-image-2.6 系列模型出图，一次一张 PNG，带代理回退与连通性诊断 | [详细介绍与分平台安装 →](docs/skills/lineeks-gpt-image-2.md) |

## 目录结构

```
skills/common/<skill>/        全平台通用 Skill（正文英文、平台中立）
skills/<agent-id>/<skill>/    仅该平台的 Skill，同名时覆盖 common 版
skills/common/<skill>/platforms/<agent>.appendix.md   平台差异，安装时追加
tools/                        构建、校验、安装与脚手架脚本
tests/                        工具链测试
template/SKILL.md             新 Skill 模板
```

平台差异只写附录，不写进正文；运行必需的文件不能放在 `platforms/`。细节见 [平台约定](docs/platforms.md) 与 [命名规范](docs/naming.md)。

## 文档

- [安装说明](docs/install.md)
- [平台约定](docs/platforms.md)
- [命名规范](docs/naming.md)
- [贡献指南](CONTRIBUTING.md)
- [变更记录](CHANGELOG.md)
- [给 Agent 的说明](AGENTS.md)
- [给 Claude Code 的说明](CLAUDE.md)

## 许可

[Apache-2.0](LICENSE)。
