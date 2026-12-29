# 平台安装目录

本仓库的 Skill 遵循通用 Agent Skills 标准：内容平台中立，安装就是复制 `skills/<skill-name>/`。没有安装脚本、平台副本、`platforms/` 附录或按平台改写的构建产物。

## 通用

- 所有平台都以 `SKILL.md` frontmatter 的 `name` + `description` 作为发现与触发依据。
- Skill 正文、脚本与注释用英文；中文请求可通过英文 `description` 语义匹配。
- 交付方式由正文按平台能力自适应：富媒体卡片 → 附件/图片块 → 本地预览 → 绝对路径。
- 正文控制在 500 行内，细节放 `references/` 按需加载。

## 安装目录

| 平台 | 目录 | 说明 |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/<skill>/` | 也可通过插件市场安装；`.claude-plugin/marketplace.json` 指向 `./skills` |
| OpenAI Codex | `~/.codex/skills/<skill>/` | 自然语言命中 description，或显式写 `$<skill-name>` |
| WorkBuddy | `~/.workbuddy/skills/<skill>/` | 只使用标准 frontmatter；平台侧资源由客户端生成 |
| 豆包 Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\<skill>\` | 仅 Windows；安装后重启会话以重新加载 Skill 元数据 |

安装由 Agent 完成：读取根目录 [`agent-install.md`](../agent-install.md)，只复制用户选择的 Skill 目录。不要复制本地 `config.json`，不要改写 `SKILL.md`。

## 平台差异

平台差异只影响“怎么展示结果”，不影响 Skill 内容：

- 有富媒体卡片能力时，用 `<RichMediaCard>{"refs":["<absolute path>"]}</RichMediaCard>`。
- 有图片附件/图片块能力时，附上图片并给出文件名与绝对路径。
- 只有文本通道时，给出绝对路径；需要时把文件复制到当前工作目录。
- 回复语言跟随用户，不按平台写死。

## 新增平台

1. 在 [`agent-install.md`](../agent-install.md) 与本页的安装目录表中补充或确认平台目录约定。
2. 不需要新增安装脚本、`platforms/` 或平台专属 Skill 目录。
