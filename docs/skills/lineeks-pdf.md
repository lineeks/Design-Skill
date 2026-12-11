# lineeks-pdf

处理 PDF 交付物与审阅文件：结构检查、元数据与字体概览、简单 PDF 生成、校验清单，以及可选的外部工具工作流。

- **何时使用**：用户提到 `.pdf`，包括作品集、提案、打样、表单、抽取、OCR、合并、拆分、旋转、水印等。
- **不用于**：幻灯片交付（用 `lineeks-pptx`）或编辑 PDF 背后的可编辑源文件。
- **依赖**：Python 3 标准库即可运行内置脚本；高级操作需要宿主工具，未配置时会明确报告阻塞。

正文见 [`SKILL.md`](../../skills/lineeks-pdf/SKILL.md)。

## 安装

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
.\tools\install.ps1 -Agent claude   # 或 codex / workbuddy / doubao / all
```

```bash
./tools/install.sh claude           # 或 codex / workbuddy / all
```

## 使用方式

```bash
python scripts/inspect_pdf.py input.pdf --format md
python scripts/validate_pdf.py input.pdf
python scripts/create_pdf.py --spec cover.json --output cover.pdf
```

内置脚本是结构检查工具，不解码压缩页面内容；页面渲染、OCR、合并拆分等要按 `references/pdf-workflows.md` 使用已配置的宿主工具。
