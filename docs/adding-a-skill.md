# 新增一个设计 Skill

## 1. 选投放范围，建目录

```powershell
# 全平台通用
mkdir skills\common\<skill-name>\scripts

# 只给某一个平台
mkdir skills\doubao\<skill-name>
```

目录名用 ASCII、小写、短横线分隔，并与 frontmatter `name` 一致。判据：能跨平台跑就放 `common`，只有一个平台能跑才放 `skills/<agent-id>`。

## 2. 写 SKILL.md（平台中立）

```markdown
---
name: <skill-name>
description: <一句话说明能力 + 具体触发场景，写清"什么时候该用">
---

# <标题>

<做什么、怎么做、参数、输出、排错>
```

- description 是唯一触发机制，把「何时使用」写在这里，正文不要再写「何时使用本技能」
- 正文保持平台无关：不写某个平台的工具名、交付语法、安装路径
- 需要确定性执行的逻辑放 `scripts/`，不要每次让模型现写

## 3. 写平台片段（按需）

只在需要差异化的平台才写 `platforms/<agent-id>.appendix.md`，内容形如：

```markdown
## 平台适配：<平台名>

- 安装位置：...
- 交付/展示方式：...
- 该平台特有约束：...
```

平台专用文件（例如 Codex 的 `openai.yaml`）放在 `platforms/`，在 `agents.json` 的 `files` 里声明 `from` → `to` 映射。

## 4. 登记与构建

1. 若该平台尚不存在，在 `agents.json` 的 `agents` 数组加一条
2. 运行 `python tools/build.py` 生成 `dist/<agent>/<skill>/`
3. 运行 `python tools/check.py` 校验
4. 需要装到本机就 `python tools/install.py --agents <agent-id>`

## 5. 提交

拆小提交：`feat(<skill>): 添加 SKILL.md`、`feat(<skill>): 添加脚本`、`chore: 登记新平台`。发布时把 `dev` 合并到 `main` 并打 tag。
