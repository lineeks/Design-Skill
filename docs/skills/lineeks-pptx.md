# lineeks-pptx

创建、编辑、检查并校验 PowerPoint 演示文稿（`.pptx` / `.potx`）：结构化 deck、主题化版式、演讲者备注、文件结构检查、对比度与文字溢出风险检查。

- **何时使用**：用户提到 deck、slides、presentation、pitch、模板或 `.pptx` / `.potx` 文件。
- **不用于**：普通图片、纯 PDF 交付物，或不涉及 PowerPoint 文件的文档任务。
- **依赖**：Python 3 标准库；外部 Office / 渲染工具仅用于可选视觉 QA。

正文见 [`SKILL.md`](../../skills/lineeks-pptx/SKILL.md)。

## 安装

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
.\tools\install.ps1 -Agent claude   # 或 codex / workbuddy / doubao / all
```

```bash
./tools/install.sh claude           # 或 codex / workbuddy / all
```

安装位置：`~/.claude/skills/lineeks-pptx`（其他平台见 `docs/platforms.md`）。

## 使用方式

1. 按 `references/deck-spec.md` 写 UTF-8 JSON spec。
2. 生成：`python scripts/create_deck.py --spec deck.json --output outputs/deck.pptx`
3. 查看文字与备注：`python scripts/inspect_pptx.py outputs/deck.pptx`
4. 校验：`python scripts/validate_pptx.py outputs/deck.pptx`
5. 如果有渲染器，把每页转成图片再看一遍；没有就明确说明只做了结构与内容检查。

设计原则见 `references/design-rules.md`。脚本不会修改已有文件，问题应通过修改 spec 后重新生成解决。
