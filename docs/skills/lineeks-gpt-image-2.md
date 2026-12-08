# lineeks-gpt-image-2

通过任意 OpenAI 兼容图像网关调用 **gpt-image-2.6** 系列模型出图：一次请求一张 PNG，走系统代理并自动回退直连，带连通性诊断。

- **何时使用**：用户点名 GPT-image-2 / gpt-image-2.6 系列模型，或指定走某个 OpenAI 兼容图像网关。
- **不用于**：用户只说「帮我画一张」时走平台内置生图；两者不要同时调用。
- **依赖**：Python 3、可访问网关的网络、Skill 目录下的 `config.json`。

正文以英文维护，见 [`SKILL.md`](../../skills/common/lineeks-gpt-image-2/SKILL.md)；本页是中文介绍与安装入口。

## 安装

先克隆仓库：

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
```

选一个平台。安装脚本会把 `platforms/<agent>.appendix.md` 追加到已安装的 `SKILL.md`，并删除 `platforms/`。

### Claude Code

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 Claude Code。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh claude，Windows 用 .\tools\install.ps1 -Agent claude。
完成后确认 ~/.claude/skills/lineeks-gpt-image-2/SKILL.md 末尾有「## Platform adaptation: Claude Code」，
告诉我安装路径，并提醒我补 config.json。
```

**手动安装：** `./tools/install.sh claude`（Windows：`.\tools\install.ps1 -Agent claude`）
**安装位置：** `~/.claude/skills/lineeks-gpt-image-2`

### OpenAI Codex

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 OpenAI Codex。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh codex，Windows 用 .\tools\install.ps1 -Agent codex。
完成后确认 ~/.codex/skills/lineeks-gpt-image-2/SKILL.md 末尾有「## Platform adaptation: Codex」，
告诉我安装路径，并提醒我补 config.json。
```

**手动安装：** `./tools/install.sh codex`（Windows：`.\tools\install.ps1 -Agent codex`）
**安装位置：** `~/.codex/skills/lineeks-gpt-image-2`

### WorkBuddy

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 WorkBuddy。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh workbuddy，Windows 用 .\tools\install.ps1 -Agent workbuddy。
完成后确认 ~/.workbuddy/skills/lineeks-gpt-image-2/SKILL.md 末尾有「## Platform adaptation: WorkBuddy」，
告诉我安装路径，并提醒我补 config.json。
```

**手动安装：** `./tools/install.sh workbuddy`（Windows：`.\tools\install.ps1 -Agent workbuddy`）
**安装位置：** `~/.workbuddy/skills/lineeks-gpt-image-2`

### 豆包（Doubao Work，仅 Windows）

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到豆包（Doubao Work）。
在 PowerShell 里、仓库根目录运行：.\tools\install.ps1 -Agent doubao。
完成后确认安装目录下的 SKILL.md 末尾有「## Platform adaptation: Doubao」，
提醒我重启豆包会话以重新加载 Skill，并在 Skill 目录里补 config.json。
```

**手动安装：** `.\tools\install.ps1 -Agent doubao`
**安装位置：** `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2`

## 配置

在安装后的 Skill 目录里，把 `config.example.json` 复制为 `config.json`：

```json
{
  "base_url": "https://your-gateway.example.com/v1",
  "api_key": "YOUR_API_KEY",
  "model": "gpt-image-2.6",
  "default_size": "1024x1024",
  "response_format": "b64_json",
  "force_ipv4": true,
  "use_system_proxy": true,
  "fallback_to_direct": true,
  "proxy": ""
}
```

`base_url` 必须是网关的 `/v1` 地址；缺 `base_url` 或 `api_key` 时脚本直接报错，不会静默 404。可选模型：`gpt-image-2.6`（默认）、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`、`gpt-image-2.6-4k`。

## 使用

1. 把提示词写成 UTF-8 文件，避免中文经命令行被转码。
2. 运行脚本（路径用绝对路径）：

```powershell
python "<skill_dir>\scripts\generate_image.py" --prompt-file "<输出目录>\prompts\poster.txt" --output "<输出目录>\poster-1.png" --size 1024x1024
```

3. 成功时 stdout 末行为 `preview_path=<绝对路径>`，取该路径交付。
4. 失败先诊断：

```powershell
python "<skill_dir>\scripts\generate_image.py" --diagnose
```

| 用途 / 比例 | `--size` |
| --- | --- |
| 1:1、头像、商品主图、卡片 | `1024x1024` |
| 横版 16:9、3:2、4:3、1.91:1、Banner | `1536x1024` |
| 竖版 4:5、3:4、2:3、9:16、海报、封面 | `1024x1536` |

一次请求一张。要 N 张就循环 N 次，文件名带序号，每张用各自独立的提示词。

完整参数、交付方式与排错表见 [`SKILL.md`](../../skills/common/lineeks-gpt-image-2/SKILL.md)。

## 增强构建

需要 WorkBuddy 扩展字段或想检查构建产物时：

```powershell
python tools/build.py
python tools/check.py
python tools/install.py --agents workbuddy
```

构建会从 [`VERSION`](../../VERSION) 注入 `version`，并把平台附录直接拼进 `dist/` 产物；安装脚本与直装的行为一致。
