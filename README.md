# Lineeks Design Skill

面向设计师的 Agent Skills 集合。复制即用，无构建步骤。

[English](README-EN.md) | 简体中文

`7 个 Skill` · `脚本只用 Python 标准库` · `复制目录即安装` · `Apache-2.0`

![按任务选 Skill](docs/assets/readme-skill-map-zh.svg)

## 按任务选 Skill

| Skill | 适用场景 | 主要产出 | 详情 |
| --- | --- | --- | --- |
| <a id="lineeks-gpt-image-2"></a>[`lineeks-gpt-image-2`](#lineeks-gpt-image-2) | GPT-image-2 / OpenAI 官方图片接口（含参考图编辑） | 一张 PNG，附路径、尺寸与比例 | [详情](docs/skills/lineeks-gpt-image-2.md) |
| <a id="lineeks-pptx"></a>[`lineeks-pptx`](#lineeks-pptx) | Deck、pitch、`.pptx` / `.potx` | 结构化 PPT、备注清单、校验结果 | [详情](docs/skills/lineeks-pptx.md) |
| <a id="lineeks-frontend-design"></a>[`lineeks-frontend-design`](#lineeks-frontend-design) | 网页、落地页、后台、产品界面 | 视觉计划、主题与排版规则 | [详情](docs/skills/lineeks-frontend-design.md) |
| <a id="lineeks-theme-factory"></a>[`lineeks-theme-factory`](#lineeks-theme-factory) | 色板、字体搭配、主题、tokens | 主题 JSON、预览、CSS / JSON tokens | [详情](docs/skills/lineeks-theme-factory.md) |
| <a id="lineeks-pdf"></a>[`lineeks-pdf`](#lineeks-pdf) | PDF 检查、生成、打样、OCR、表单 | PDF 报告、简单 PDF、审阅清单 | [详情](docs/skills/lineeks-pdf.md) |
| <a id="lineeks-canvas-design"></a>[`lineeks-canvas-design`](#lineeks-canvas-design) | 海报、封面、活动主视觉 | 视觉哲学、SVG，可选 PNG/PDF | [详情](docs/skills/lineeks-canvas-design.md) |
| <a id="lineeks-culture-wall"></a>[`lineeks-culture-wall`](#lineeks-culture-wall) | 校园/社区文化墙、宣传栏、导视、架空层 | 主题与内容结构、布局、材料工艺、审校与报价 | [详情](docs/skills/lineeks-culture-wall.md) |

## 工作方式

![一次请求如何穿过 Skill](docs/assets/readme-workflow-zh.svg)

- `description` 是唯一触发器，Agent 用它判断该不该加载这个 Skill。
- `SKILL.md` 是短索引：Scope → Capability tiers → References → Workflow，控制在 200 行以内。
- 每个 Skill 都写明 Core / Enhanced / Fallback 三档；缺工具或缺关键信息时如实说明阻塞，不假装执行过。

## Skill 简介

### lineeks-gpt-image-2

通过 OpenAI 官方 Images API 调用 GPT-image-2 系列模型，一次返回一张 PNG；传 `--image` 时走 `images/edits`，可带一张或多张参考图做编辑，`--mask` 可做局部重绘。密钥只从本地 `config.json` 或 `OPENAI_API_KEY` 读取。适合明确点名 GPT-image-2 或官方接口的任务。

### lineeks-pptx

从 JSON spec 生成结构化 PowerPoint，支持标题页、内容页、对比页、时间线、章节页和演讲者备注。可检查文字、备注、ZIP/XML 结构、对比度和字号下限。

### lineeks-frontend-design

为网页与产品界面提供视觉决策框架：主题、配色、字体、布局、文案和反模板化自检。适合落地页、后台、仪表盘和视觉改版。

### lineeks-theme-factory

内置 10 套主题，支持对比度校验、HTML 预览，以及导出 CSS / JSON design tokens。用于跨 PPT、网页、文档和图像作品复用色板与字体。

### lineeks-pdf

检查 PDF 结构、元数据、字体和表单字段，也能生成简单矢量 PDF。高级操作有明确工作流，未配置工具时会如实报告阻塞。

### lineeks-canvas-design

先写视觉哲学，再用确定性脚本生成 SVG 海报、封面和静态视觉作品。支持四种母题；PNG/PDF 需要宿主转换器。

### lineeks-culture-wall

从项目资料出发规划校园或社区文化墙：主题与内容结构、版面与视觉方向、材料与工艺备注、审计检查点和报价结构。出图交给 `lineeks-gpt-image-2`，矢量图与主题 token 可配合 `lineeks-canvas-design` 和 `lineeks-theme-factory`。

## 安装

把对应的极简 Prompt 发给 Agent，它会自动安装。

```text
安装 lineeks-gpt-image-2
```

```text
安装 lineeks-pptx
```

```text
安装 lineeks-frontend-design
```

```text
安装 lineeks-theme-factory
```

```text
安装 lineeks-pdf
```

```text
安装 lineeks-canvas-design
```

```text
安装 lineeks-culture-wall
```

```text
安装全部 Lineeks 设计 Skill
```

仓库地址由 Agent 自行补全；安装索引见根目录 [`agent-install.md`](agent-install.md)。

## 一个 Skill 目录长什么样

![Skill 目录结构](docs/assets/readme-anatomy-zh.svg)

目录规范、校验命令与新增 Skill 流程见 [CONTRIBUTING.md](CONTRIBUTING.md)；命名规则见 [docs/naming.md](docs/naming.md)。

## 文档

- [安装说明](docs/install.md)
- [Agent 安装索引](agent-install.md)
- [平台目录](docs/platforms.md)
- [命名规范](docs/naming.md)
- [贡献指南](CONTRIBUTING.md)
- [变更记录](CHANGELOG.md)

## 开发与校验

```powershell
python tools/check.py
python -m pytest
python -m ruff check tools tests
```

## 许可

[Apache-2.0](LICENSE)。