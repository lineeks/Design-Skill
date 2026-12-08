# 安装说明

## 前置条件

- Git。
- Python 3：运行 Skill 里的脚本需要；安装脚本本身不依赖 Python。
- 目标平台已安装：安装脚本只往已存在的平台目录复制，父目录不存在时会 `skip` 并说明原因。

## 方式一：复制安装（推荐）

安装就是复制目录，没有构建步骤，也不会改写 `SKILL.md`：

```powershell
# Windows
.\tools\install.ps1 -Agent codex            # codex / claude / workbuddy / doubao / all
.\tools\install.ps1 -Agent all -DryRun      # 只看会复制到哪里
```

```bash
# macOS / Linux
./tools/install.sh codex                    # codex / claude / workbuddy / all
./tools/install.sh all --dry-run
```

豆包的安装目录是 Windows 专有路径，`tools/install.sh` 会拒绝 `doubao`，请在 Windows 上用 `tools/install.ps1`。

手工等价：

```bash
cp -R skills/lineeks-gpt-image-2 ~/.claude/skills/
```

脚本与手工复制都会得到同一份 Skill；复制后脚本会清掉本地 `config.json` 与遗留的 `platforms/`、`__pycache__/`，避免把密钥带到安装目录。

## 方式二：交给 Agent

[README](../README.md) 有一段可直接复制的安装提示词；给 Agent 的安装索引在 [agent-install.md](agent-install.md)；只想装某一个 Skill 时，用 [Skill 详情页](skills/lineeks-gpt-image-2.md) 里的分平台提示词。

## 安装之后

1. 在安装后的 Skill 目录里把 `config.example.json` 复制为 `config.json`，填入 `api_key`；也可以直接设置环境变量 `OPENAI_API_KEY`。
2. 默认接口是 OpenAI 官方地址 `https://api.openai.com/v1`；只有走代理或兼容端点时才需要改 `base_url`。
3. 豆包在安装或重装后需要重启会话，Skill 元数据才会重新加载。
4. 校验安装结果：安装目录里的 `SKILL.md` 应与 `skills/lineeks-gpt-image-2/SKILL.md` 完全一致；目录里不应有 `config.json`、`platforms/` 或 `agents/`。

## 卸载

删除安装目录下的 Skill 文件夹即可，例如：

```powershell
Remove-Item "$env:USERPROFILE\.claude\skills\lineeks-gpt-image-2" -Recurse
```

## 排错

| 现象 | 原因与处理 |
| --- | --- |
| 安装时出现 `skip <agent>: ... not found` | 该平台的父目录不存在，先启动一次对应平台或手动建目录 |
| `./tools/install.sh: bad interpreter` | 脚本被 CRLF 破坏；仓库已通过 `.gitattributes` 固定 LF，重新 clone 或用 `dos2unix` 修复 |
| 安装后触发不到 Skill | 豆包需重启会话；其他平台重启客户端，或检查 `SKILL.md` frontmatter 的 `description` |
| `Missing API key` | `config.json` 未填 `api_key`，也没有设置 `OPENAI_API_KEY` |
| HTTP 401 | 密钥无效或已撤销 |
| HTTP 403 | 密钥或账号无权访问指定模型 |
| HTTP 404 | `base_url` 或 `model` 不正确 |
| HTTP 429 | 触发限流或额度不足；稍后重试或检查账号套餐 |
