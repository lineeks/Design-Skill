---
name: lineeks-gpt-image-2
description: 豆包专用出图 Skill：用本地 Python 脚本调 OpenAI 兼容图像网关，默认模型 gpt-image-2.6（同系列 2.6-flare / 2.6-sunburst / 2.6-4k），一次一张 PNG 落盘，走系统代理并自动回退直连。当用户点名 GPT-image-2 系列模型或要求走指定兼容网关出图时使用；这类请求只用本 Skill，不要转用内置文生图。
---

# GPT-image-2 出图（豆包版）

平台：豆包（Doubao Work）。调 `POST {base_url}/images/generations`，一次一张图。

## 边界

- 用：用户点名 GPT-image-2 系列模型，或指定走某个 OpenAI 兼容网关。
- 不用：只说「帮我画一张」时走豆包内置生图；两者不要同时调用。
- 密钥只存在于本 Skill 目录下的 `config.json`，不得出现在提示词、文件名、回复或提交里。

## 目录与安装

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── config.json          # 本地生成，不入库
└── scripts/generate_image.py
```

安装位置：`%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2`。重装后需重启会话，元数据才会重新加载。

## 配置

`config.json` 不存在时，复制 `config.example.json` 改名即可（跑一次脚本也会自动生成模板）：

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

缺 `base_url` 或 `api_key` 时脚本直接报错，不要尝试调用——先让用户把字段补上。

## 出图流程（PowerShell）

1. 提示词先写成 UTF-8 文件：`<输出目录>\prompts\<ascii-name>.txt`。中文直接进命令行容易被转码或吞引号，只有纯 ASCII 短提示才用 `--prompt`。
2. 执行：

```powershell
python "<绝对路径>\scripts\generate_image.py" --prompt-file "<输出目录>\prompts\poster.txt" --output "<输出目录>\poster-1.png" --size 1024x1024
```

3. 取 stdout 末行 `preview_path=<绝对路径>` 交付。
4. 失败先跑诊断，不要手写 curl 或内联 Python：

```powershell
python "<绝对路径>\scripts\generate_image.py" --diagnose
```

## 尺寸

| 用途 / 比例 | `--size` |
| --- | --- |
| 1:1、头像、商品主图、卡片 | `1024x1024` |
| 横版 16:9、3:2、4:3、1.91:1、Banner | `1536x1024` |
| 竖版 4:5、3:4、2:3、9:16、海报、封面 | `1024x1536` |

只支持这三档。要超长比例时按最接近档出图并说明是近似值；被网关拒收就退回 `1024x1024`。

## 多图

一次请求一张。要 N 张就循环 N 次，文件名带序号（`poster-1.png`、`poster-2.png`），每张用各自独立的提示词。

## 交付（豆包固定写法）

生成后必须用富媒体卡片展示，不要用 `present_files`：

```
<RichMediaCard>{"refs":["<绝对路径>"]}</RichMediaCard>
```

回复用中文，写明尺寸、比例和落盘位置；不要把 API key 贴进回复。多张图放在同一张卡片里，超过 6 张拆成多张卡片。

## 排错

| 现象 | 处理 |
| --- | --- |
| `Missing base_url` / `Missing API key` | `config.json` 字段未填 |
| HTTP 401 | key 无效或已撤销 |
| HTTP 403 且提到 GPT-image-2 | 令牌未开通该模型分组 |
| HTTP 404 | `base_url` 路径不对，或网关未暴露 `/images/generations` |
| HTTP 503 `No available compatible accounts` | 网关暂无可用渠道，脚本已自动重试 |
| `WinError 10061` | 系统代理失效，保持 `fallback_to_direct` 或加 `--no-system-proxy` |
| DNS 解析失败 | 保持 `use_system_proxy: true`，先修系统代理 |
| 只返回 `url` 无 `b64_json` | 脚本会自动下载，同域地址带 Bearer |

`diagnosis=reachable_authenticated` 表示网络与 key 均可用；`reachable_auth_failed` 是配置问题；`network_error` 才是网络或地址问题。
