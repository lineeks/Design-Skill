---
name: lineeks-gpt-image-2
description: 用本 Skill 自带的本地 Python 脚本调用任意 OpenAI 兼容图像接口（默认模型 gpt-image-2.6，含 2.6-flare / 2.6-sunburst / 2.6-4k），一次生成一张 PNG 并落盘。当用户点名 GPT-image-2 系列或 gpt-image-2.6 出图、指定走自建/第三方兼容网关而不是内置生图工具时使用；这类请求只用本 Skill，不要转用内置文生图。
---

# GPT-image-2 出图

调 `POST {base_url}/images/generations`，按次计费，一次返回一张图。

## 边界

- 用：用户点名 GPT-image-2 系列模型，或指定走某个 OpenAI 兼容图像网关出图。
- 不用：用户只说「帮我画一张」时走豆包内置生图；本 Skill 仅在点名模型或指定接口时启用，两者不要同时调用。
- 密钥只存在于 `<skill_dir>/config.json`。提示词、输出文件名、日志、提交内容里都不得出现密钥。

## 目录

```
lineeks-gpt-image-2/
├── SKILL.md
├── config.json          # 本地密钥与网关地址，已被 .gitignore 排除
├── config.example.json  # 配置模板
└── scripts/generate_image.py
```

`<skill_dir>` 指本 SKILL.md 所在目录；脚本默认读写同目录下的 `config.json`。

## 首次配置

1. `config.json` 不存在时，复制 `config.example.json` 为 `config.json`（或直接跑一次脚本，它会自动生成模板并提示）。
2. 填 `base_url`：网关的 `/v1` 地址，例如 `https://你的域名/v1`。**这一项没有默认值，必须由用户提供**，不要自己猜域名。
3. 填 `api_key`：用户在该网关控制台复制的令牌，令牌分组需具备该图像模型权限。
4. 缺 `base_url` 或 `api_key` 时不要尝试调用，直接告诉用户要改哪个文件的哪个字段。
5. `model` 默认 `gpt-image-2.6`；同系列可换 `gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`、`gpt-image-2.6-4k`。

```json
{
  "base_url": "https://你的域名/v1",
  "api_key": "在这里填令牌",
  "model": "gpt-image-2.6",
  "default_size": "1024x1024",
  "response_format": "b64_json",
  "force_ipv4": true,
  "use_system_proxy": true,
  "fallback_to_direct": true,
  "proxy": ""
}
```

## 出图流程（Windows / PowerShell）

1. **先把提示词写成 UTF-8 文件**：`<输出目录>\prompts\<ascii-name>.txt`。这是默认路径——中文直接进命令行容易被转码或吞掉引号，只有纯 ASCII 的短提示才用 `--prompt`。
2. 运行脚本（路径用绝对路径，双引号包住）：

```powershell
python "<skill_dir>\scripts\generate_image.py" --prompt-file "<输出目录>\prompts\glass-cup.txt" --output "<输出目录>\glass-cup.png" --size 1024x1024
```

3. 成功时 stdout 最后一行是 `preview_path=<绝对路径>`，取这个路径交付。
4. 需要换尺寸、换模型、换配置目录时用参数：`--size`、`--config`、`--no-system-proxy`、`--no-direct-fallback`。
5. 失败先跑诊断，不要手写 curl / 内联 Python 试探：

```powershell
python "<skill_dir>\scripts\generate_image.py" --diagnose
```

## 尺寸

| 用户要的比例 / 用途 | `--size` |
| --- | --- |
| 1:1、头像、电商主图、商品卡 | `1024x1024` |
| 横版 16:9、3:2、4:3、1.91:1、Banner | `1536x1024` |
| 竖版 4:5、3:4、2:3、9:16、海报、封面 | `1024x1536` |

接口通常只认这三档。用户要超长比例（如 1:3、3:1）时按最接近的档出图，并在回复里说明像素比例是近似值、需要的话可再裁剪；网关拒收某个 size 时退回 `1024x1024`。

## 多图

一次请求只返回一张。要 N 张就循环调用 N 次，文件名带序号（`poster-1.png`、`poster-2.png`），每张用各自独立的提示词描述，不要靠同一提示词重复调用来凑差异。

## 交付

本地图片一律走富媒体卡片，不要用 `present_files`：

```
<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>
```

回复用中文，写明尺寸、比例和落盘位置；不要把 API key 贴进回复。

## 排错

| 现象 | 处理 |
| --- | --- |
| `Missing base_url` / `Missing API key` | `config.json` 里对应字段没填，让用户补上 |
| HTTP 401 / Authorization Required | key 无效或已撤销，让用户换令牌 |
| HTTP 403 且提到 GPT-image-2 | 网络通，但账号/令牌没有开通该模型分组 |
| HTTP 404 | `base_url` 路径不对（多半少了或多写了 `/v1`），或网关未暴露 `/images/generations`；先确认地址再重试 |
| HTTP 503 `No available compatible accounts` | 网关暂无可用渠道，脚本已自动退避重试；仍失败就提示稍后再试，改代理或换 key 无用 |
| `WinError 10061` / actively refused | 本地系统代理失效，保持 `fallback_to_direct: true`，或加 `--no-system-proxy` 直连 |
| DNS 解析失败 / 超时 | 保持 `use_system_proxy: true`；系统代理本身坏了就先修代理 |
| 返回里只有 `url` 没有 `b64_json` | 脚本会自动下载，同域图片地址会带 Bearer；无需手工处理 |
| 响应结构变了 | 打印原始 JSON 看形状，改脚本时保留「密钥只从文件读」这一点 |

`diagnosis=reachable_authenticated` 表示网络和 key 都可用；`reachable_auth_failed` 是配置/key 问题；`network_error` 才是网络或地址问题。
