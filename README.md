# lineeks-gpt-image-2

豆包（Doubao Work）专用 Skill：用本地 Python 脚本调用任意 OpenAI 兼容图像接口，按 `gpt-image-2` 系列模型出图并落盘为 PNG。

## 能力

- 支持模型：`gpt-image-2.6`（默认）、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`、`gpt-image-2.6-4k`
- 接口：`POST {base_url}/images/generations`，一次返回一张图
- 输出：PNG；优先 `b64_json`，仅返回 `url` 时自动下载（同域地址会带 Bearer）
- 网络：默认 IPv4、走系统代理，代理失效时自动回退直连；503 等瞬时故障有界退避重试
- 诊断：`--diagnose` 输出 DNS、代理模式、未认证/已认证探测结果与结论

## 目录

```
lineeks-gpt-image-2/                 # 仓库根
├── README.md
└── lineeks-gpt-image-2/             # Skill 包本体
    ├── SKILL.md                     # 触发条件与使用说明
    ├── config.example.json          # 配置模板
    ├── .gitignore                   # 排除 config.json / prompts / outputs
    └── scripts/
        └── generate_image.py        # 出图脚本（仅标准库）
```

## 安装

把 `lineeks-gpt-image-2/` 子目录整体放进豆包的用户 Skill 目录：

```
C:\Users\<你的用户名>\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2
```

重启会话后，`SKILL.md` 的 description 会被加载，点名 GPT-image-2 系列出图时自动触发。

## 配置

在 Skill 目录内复制模板为 `config.json` 并按实际网关填写（也可以直接跑一次脚本，它会自动生成模板并提示）：

```powershell
cd lineeks-gpt-image-2
Copy-Item config.example.json config.json
```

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

- `base_url` 没有默认值，必须写网关的 `/v1` 地址；缺省时脚本直接报错，不会静默 404。
- `api_key` 只从 `config.json` 读取，不要写进环境变量、提示词或提交记录。
- `config.json` 已在 `.gitignore` 中，不会进版本库。

## 使用

Windows / PowerShell：

```powershell
# 以下命令在仓库根执行，脚本用绝对路径或相对路径均可
# 中文提示词先落成 UTF-8 文件，避免命令行转码
python lineeks-gpt-image-2\scripts\generate_image.py --prompt-file "outputs\prompts\glass-cup.txt" --output "outputs\glass-cup.png" --size 1024x1024

# 纯 ASCII 短提示可直接传
python lineeks-gpt-image-2\scripts\generate_image.py --prompt "a glass cup on white desk" --output "outputs\cup.png"

# 先做连通性与鉴权诊断
python lineeks-gpt-image-2\scripts\generate_image.py --diagnose
```

成功时 stdout 末行为 `preview_path=<绝对路径>`。在豆包中交付图片时用富媒体卡片引用该绝对路径。

### 尺寸

| 用途 / 比例 | `--size` |
| --- | --- |
| 1:1、头像、电商主图、商品卡 | `1024x1024` |
| 横版 16:9、3:2、4:3、1.91:1、Banner | `1536x1024` |
| 竖版 4:5、3:4、2:3、9:16、海报、封面 | `1024x1536` |

接口通常只支持这三档；网关拒收某个尺寸时退回 `1024x1024`。

### 参数

| 参数 | 说明 |
| --- | --- |
| `--prompt` | 提示词文本（建议仅用于纯 ASCII 短提示） |
| `--prompt-file` | UTF-8 提示词文件路径，优先于 `--prompt` |
| `--output` | 输出 PNG 路径，自动创建父目录 |
| `--size` | 覆盖 `default_size` |
| `--config` | 指定配置文件（默认 `<skill_dir>/config.json`） |
| `--response-format` | 覆盖 `response_format` |
| `--diagnose` | 只做诊断，不出图 |
| `--use-system-proxy` / `--no-system-proxy` | 本次运行强制走 / 不走系统代理 |
| `--no-direct-fallback` | 代理失败时不回退直连 |
| `--no-force-ipv4` | 允许 IPv6 解析结果 |

## 排错

| 现象 | 处理 |
| --- | --- |
| `Missing base_url` / `Missing API key` | `config.json` 对应字段未填 |
| HTTP 401 | key 无效或已撤销，更换令牌 |
| HTTP 403 且提到 GPT-image-2 | 令牌未开通该模型分组 |
| HTTP 404 | `base_url` 路径不对（少写或多写 `/v1`），或网关未暴露 `/images/generations` |
| HTTP 503 `No available compatible accounts` | 网关暂无可用渠道，脚本已自动重试；改代理或换 key 无效 |
| `WinError 10061` | 系统代理失效，保持 `fallback_to_direct` 或加 `--no-system-proxy` |
| DNS 解析失败 | 保持 `use_system_proxy: true`；代理本身故障需先修代理 |

`diagnosis=reachable_authenticated` 表示网络与 key 均可用；`reachable_auth_failed` 是配置或 key 问题；`network_error` 才是网络或地址问题。

## 分支

- `main`：阶段性发布的稳定版本，发布时打 tag
- `dev`：日常开发分支，改动先落 `dev`，验证后合并回 `main`
