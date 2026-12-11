# 安装说明

安装就是复制 `skills/<skill-name>/` 到目标客户端的 Agent Skills 目录。没有构建步骤，也没有安装脚本。

## 交给 Agent

README 中每个 Skill 都有一个极简安装 Prompt。复制它发给 Agent 即可，例如：

```text
安装 lineeks-pptx
```

根目录 [`agent-install.md`](../agent-install.md) 是给 Agent 看的 Skill 目录索引。Agent 会自行判断目标平台并完成复制。

## 平台目录

| 平台 | 目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/<skill>` |
| OpenAI Codex | `~/.codex/skills/<skill>` |
| WorkBuddy | `~/.workbuddy/skills/<skill>` |
| 豆包 Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\<skill>` |

更多说明见 [平台目录](platforms.md)。

## 校验安装结果

- 安装目录中有 `SKILL.md`。
- `SKILL.md` 与仓库源文件一致。
- 安装目录里没有 `config.json`、`platforms/` 或 `agents/`。
- 需要脚本的 Skill 有 `scripts/` 目录。
