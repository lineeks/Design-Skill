# 安装说明

## 前置条件

- Git。
- Python 3：运行 Skill 里的脚本需要；安装脚本本身不依赖 Python。
- 目标平台已安装：安装脚本只往已存在的平台目录复制，父目录不存在时会 `skip` 并说明原因。

## 方式一：直装（推荐）

按 scope 复制源目录，再把 `platforms/<agent>.appendix.md` 追加到已安装的 `SKILL.md`，最后删除 `platforms/`。不需要构建。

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

手工等价（仅供理解，不推荐照抄）：

```bash
cp -R skills/common/lineeks-gpt-image-2 ~/.claude/skills/
```

手工复制不会追加平台附录。没有附录时，正文里的自适应交付说明仍然可用，但平台硬性规则（例如豆包的富媒体卡片）不会生效；需要这些规则时请跑安装脚本。

## 方式二：交给 Agent

[README](../README.md) 有一段可直接复制的安装提示词；给 Agent 的安装索引在 [agent-install.md](agent-install.md)；只想装某一个 Skill 时，用 [Skill 详情页](skills/lineeks-gpt-image-2.md) 里的分平台提示词。

## 方式三：增强构建（需要平台扩展字段时）

WorkBuddy 的 `version` / `origin` / 双语 description，或想把平台附录拼进 `dist/` 产物时使用：

```powershell
python tools/build.py          # -> dist/<agent>/<skill>/
python tools/check.py          # 必须先 build
python tools/install.py --agents workbuddy --dry-run
python tools/install.py --agents codex --only-skill lineeks-gpt-image-2
```

- `dist/` 是生成物，git 忽略，永不手改；改 `skills/` 后重新 build。
- 构建从 [`VERSION`](../VERSION) 注入 frontmatter `version`，不要手写版本号。
- `tools/install.py --skip-build` 使用现有 `dist/`。

## 安装之后

1. 在安装后的 Skill 目录里把 `config.example.json` 复制为 `config.json`，填入 `base_url` 与 `api_key`。
2. 豆包在重装后需要重启会话，Skill 元数据才会重新加载。
3. 校验安装结果：`SKILL.md` 末尾应出现 `## Platform adaptation: <平台>`；目录里不应有 `platforms/` 或 `config.json`。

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
| 目录里没有平台附录 | 用了手工 `cp`；改用安装脚本，或手动把 `platforms/<agent>.appendix.md` 追加到 `SKILL.md` |
| `Missing base_url` / `Missing API key` | `config.json` 未填，对应错误会给出文件路径 |
