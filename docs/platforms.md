# 平台安装目录

本仓库的 Skill 遵循通用 Agent Skills 标准：内容平台中立，安装就是复制 `skills/<skill-name>/`。没有平台副本、没有 `platforms/` 附录，也没有按平台改写的构建产物。

## 通用

- 所有平台都以 `SKILL.md` 的 frontmatter `name` + `description` 作为发现与触发依据，正文只在触发后加载。
- Skill 正文、脚本与注释用英文；`description` 用英文不会影响中文请求的语义匹配。
- 交付方式由正文按平台能力自适应：优先富媒体卡片，其次是附件/图片块、本地预览、绝对路径。
- 正文控制在 500 行内，细节放 `references/`（按需加载）。

## 安装目录

| 平台 | 目录 | 说明 |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/<skill>/` | 也可以从插件市场安装；`.claude-plugin/marketplace.json` 指向 `./skills` |
| OpenAI Codex | `~/.codex/skills/<skill>/` | 自然语言命中 description，或显式写 `$<skill-name>` |
| WorkBuddy | `~/.workbuddy/skills/<skill>/` | 只使用标准 frontmatter；`_icon.jpg`、`_skillhub_meta.json` 由平台侧生成 |
| 豆包 Doubao Work | `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\<skill>\` | 仅 Windows；安装或重装后重启会话以重新加载 Skill 元数据 |

安装脚本：

```powershell
# Windows
.\tools\install.ps1 -Agent codex            # codex / claude / workbuddy / doubao / all
```

```bash
# macOS / Linux（豆包仅 Windows）
./tools/install.sh codex                    # codex / claude / workbuddy / all
```

手工等价：`cp -R skills/<skill> ~/.claude/skills/`。脚本复制后会清掉本地 `config.json` 与遗留的 `platforms/`、`__pycache__/`。

## 平台差异

平台差异只影响“怎么展示结果”，不影响 Skill 内容：

- 有富媒体卡片能力时，用 `<RichMediaCard>{"refs":["<absolute path>"]}</RichMediaCard>`。
- 有图片附件/图片块能力时，附上图片并给出文件名与绝对路径。
- 只有文本通道时，给出绝对路径；需要时把文件复制到当前工作目录。
- 回复语言跟随用户，不按平台写死。

## 新增平台

1. 在 `tools/install.ps1` 与 `tools/install.sh` 的目标目录表中加一条。
2. 在 `docs/platforms.md` 与本页的安装目录表中补一行。
3. 在 `.github/workflows/ci.yml` 的安装冒烟测试里加断言（复制后 `SKILL.md` 与源文件一致、无 `config.json`、无 `platforms/`、无 `agents/`）。
4. 不需要新增 `platforms/` 或平台专属 Skill 目录。
