---
name: lineeks-gpt-image-2
description: 用本地 Python 脚本调用 OpenAI 兼容图像网关出图（默认模型 gpt-image-2.6，含 2.6-flare / 2.6-sunburst / 2.6-4k），一次一张 PNG 落盘，支持代理回退与连通性诊断。当用户点名 GPT-image-2 系列模型、要求走指定兼容网关而非平台内置生图时使用；这类请求只用本 Skill，不要转用内置文生图。
---

# GPT-image-2 出图

调 `POST {base_url}/images/generations`，一次一张图，按网关计费。

## 边界

- 用：用户点名 GPT-image-2 系列模型，或指定走某个 OpenAI 兼容图像网关。
- 不用：用户只说「帮我画一张」时走平台内置生图；本 Skill 仅在点名模型或指定接口时启用，两者不要同时调用。
- 密钥只存在于 `<skill_dir>/config.json`。提示词、输出文件名、日志、提交内容里都不得出现密钥。

## 目录

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── config.json          # 本地生成，不随仓库分发
└── scripts/
    └── generate_image.py
```

`<skill_dir>` 指本 SKILL.md 所在目录；脚本默认读写同目录下的 `config.json`，仅用 Python 标准库。

## 配置

`config.json` 不存在时，复制 `config.example.json` 一份改名即可（也可直接跑一次脚本，它会生成模板并提示）：

```json
{
  "base_url": "https://你的网关域名/v1",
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

- `base_url` 无默认值，必须写网关的 `/v1` 地址；缺省时脚本报 `Missing base_url`，不会静默 404。
- `api_key` 未填时脚本报 `Missing API key`；这种情况不要调用，直接告诉用户改哪个字段。
- 可选模型：`gpt-image-2.6`（默认）、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`、`gpt-image-2.6-4k`。

## 出图流程

1. **先把提示词写成 UTF-8 文件**：`<输出目录>/prompts/<ascii-name>.txt`。中文直接进命令行容易被转码或吞掉引号；只有纯 ASCII 短提示才用 `--prompt`。
2. 运行脚本（路径用绝对路径）：

```powershell
python "<skill_dir>/scripts/generate_image.py" --prompt-file "<输出目录>/prompts/glass-cup.txt" --output "<输出目录>/glass-cup.png" --size 1024x1024
```

3. 成功时 stdout 末行为 `preview_path=<绝对路径>`，取该路径交付。
4. 可调参数：`--size`、`--response-format`、`--config`、`--use-system-proxy`、`--no-system-proxy`、`--no-direct-fallback`、`--no-force-ipv4`。
5. 失败先诊断，不要手写 curl 或内联 Python 试探：

```powershell
python "<skill_dir>/scripts/generate_image.py" --diagnose
```

## 尺寸

| 用途 / 比例 | `--size` |
| --- | --- |
| 1:1、头像、电商主图、商品卡 | `1024x1024` |
| 横版 16:9、3:2、4:3、1.91:1、Banner | `1536x1024` |
| 竖版 4:5、3:4、2:3、9:16、海报、封面 | `1024x1536` |

接口通常只支持这三档。要超长比例（1:3、3:1 等）时按最接近的档出图并说明是近似比例；网关拒收某个尺寸时退回 `1024x1024`。

## 多图

一次请求只返回一张。要 N 张就循环调用 N 次，文件名带序号（`poster-1.png`、`poster-2.png`），每张用各自独立的提示词，不要靠同一提示词重复调用凑差异。

## 排错

| 现象 | 处理 |
| --- | --- |
| `Missing base_url` / `Missing API key` | `config.json` 对应字段未填 |
| HTTP 401 | key 无效或已撤销，换令牌 |
| HTTP 403 且提到 GPT-image-2 | 令牌未开通该模型分组 |
| HTTP 404 | `base_url` 路径不对（少写或多写 `/v1`），或网关未暴露 `/images/generations` |
| HTTP 503 `No available compatible accounts` | 网关暂无可用渠道，脚本已自动退避重试；改代理或换 key 无效 |
| `WinError 10061` | 本地系统代理失效，保持 `fallback_to_direct` 或加 `--no-system-proxy` |
| DNS 解析失败 | 保持 `use_system_proxy: true`；代理本身故障需先修代理 |
| 只返回 `url` 无 `b64_json` | 脚本会自动下载，同域图片地址会带 Bearer |

`diagnosis=reachable_authenticated` 表示网络与 key 都可用；`reachable_auth_failed` 是配置或 key 问题；`network_error` 才是网络或地址问题。

## 输出交付

生成后把 `preview_path` 指向的绝对路径交给用户，并说明尺寸、比例和落盘位置。展示方式按所在平台惯例自选：

- 支持富媒体卡片：`<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>`
- 支持图片附件/图片块：作为结果图给出，正文写文件名与绝对路径
- 支持本地图片预览：把 `preview_path` 交给预览能力
- 只有文本通道：直接给绝对路径，必要时复制到当前工作目录再说明位置

不要改动图片文件名或覆盖已有文件；不要复用同一提示词凑"多张不同图"。
