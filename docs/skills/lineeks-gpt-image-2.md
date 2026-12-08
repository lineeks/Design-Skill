# lineeks-gpt-image-2

通过 **OpenAI 官方 Images API** 调用 GPT-image-2 系列模型出图：一次请求一张 PNG，走系统代理并自动回退直连，带连通性诊断。

- **何时使用**：用户点名 GPT-image-2 / gpt-image-2 系列模型，或要求走 OpenAI 官方图像接口。
- **不用于**：用户只说「帮我画一张」时走平台内置生图；两者不要同时调用。
- **依赖**：Python 3、可访问 `api.openai.com` 的网络、`config.json` 或 `OPENAI_API_KEY`。

正文以英文维护，见 [`SKILL.md`](../../skills/lineeks-gpt-image-2/SKILL.md)；本页是中文介绍与安装入口。

## 安装

先克隆仓库：

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
```

安装脚本只复制 `skills/lineeks-gpt-image-2/`，不改写 `SKILL.md`，不追加平台附录。

### Claude Code

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 Claude Code。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh claude，Windows 用 .\tools\install.ps1 -Agent claude。
完成后确认 ~/.claude/skills/lineeks-gpt-image-2/SKILL.md 与仓库源文件一致，
告诉我安装路径，并提醒我补 config.json 或设置 OPENAI_API_KEY。
```

**手动安装：** `./tools/install.sh claude`（Windows：`.\tools\install.ps1 -Agent claude`）
**安装位置：** `~/.claude/skills/lineeks-gpt-image-2`

### OpenAI Codex

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 OpenAI Codex。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh codex，Windows 用 .\tools\install.ps1 -Agent codex。
完成后确认 ~/.codex/skills/lineeks-gpt-image-2/SKILL.md 与仓库源文件一致，
告诉我安装路径，并提醒我补 config.json 或设置 OPENAI_API_KEY。
```

**手动安装：** `./tools/install.sh codex`（Windows：`.\tools\install.ps1 -Agent codex`）
**安装位置：** `~/.codex/skills/lineeks-gpt-image-2`

### WorkBuddy

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到 WorkBuddy。
在仓库根目录运行：macOS/Linux 用 ./tools/install.sh workbuddy，Windows 用 .\tools\install.ps1 -Agent workbuddy。
完成后确认 ~/.workbuddy/skills/lineeks-gpt-image-2/SKILL.md 与仓库源文件一致，
告诉我安装路径，并提醒我补 config.json 或设置 OPENAI_API_KEY。
```

**手动安装：** `./tools/install.sh workbuddy`（Windows：`.\tools\install.ps1 -Agent workbuddy`）
**安装位置：** `~/.workbuddy/skills/lineeks-gpt-image-2`

### 豆包（Doubao Work，仅 Windows）

**复制给 Agent：**

```text
安装 lineeks-gpt-image-2 到豆包（Doubao Work）。
在 PowerShell 里、仓库根目录运行：.\tools\install.ps1 -Agent doubao。
完成后确认安装目录下的 SKILL.md 与仓库源文件一致，
提醒我重启豆包会话以重新加载 Skill，并在 Skill 目录里补 config.json 或设置 OPENAI_API_KEY。
```

**手动安装：** `.\tools\install.ps1 -Agent doubao`
**安装位置：** `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2`

## 配置

在安装后的 Skill 目录里，把 `config.example.json` 复制为 `config.json`：

```json
{
  "base_url": "https://api.openai.com/v1",
  "api_key": "YOUR_API_KEY",
  "model": "gpt-image-2",
  "default_size": "1024x1024",
  "response_format": "",
  "force_ipv4": true,
  "use_system_proxy": true,
  "fallback_to_direct": true,
  "proxy": ""
}
```

- `base_url` 默认就是 OpenAI 官方地址；只有走代理或兼容端点时才需要改。
- `api_key` 可以写在 `config.json`，也可以省略并设置环境变量 `OPENAI_API_KEY`；非占位符的 `api_key` 优先。
- `model` 必须是账号可用的官方图像模型，默认 `gpt-image-2`。
- 官方 GPT Image 模型返回 base64 图片；`response_format` 留空即可，只有端点要求时才填。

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

完整参数、交付方式与排错表见 [`SKILL.md`](../../skills/lineeks-gpt-image-2/SKILL.md)。
