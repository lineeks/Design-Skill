# Lineeks Design Skill

设计类 Agent Skill 集合。装好即用，不需要构建。

[English](README-EN.md) | 简体中文

## 安装

把下面这句话发给你的 Agent：

> 阅读 https://github.com/lineeks/Lineeks-Design-Skill/blob/main/docs/agent-install.md，帮我安装 Lineeks 设计 Skill。

它会自己判断平台、完成安装，并提醒你补配置。想自己动手，见 [安装说明](docs/install.md)。

## Skills

| Skill | 说明 |
| --- | --- |
| [`lineeks-gpt-image-2`](docs/skills/lineeks-gpt-image-2.md) | 通过 OpenAI 官方 Images API 调用 gpt-image-2 系列模型出图，一次一张 PNG，带代理回退与连通性诊断 |
| [`lineeks-pptx`](docs/skills/lineeks-pptx.md) | 用 JSON spec 生成、检查与校验 PowerPoint deck，含主题化版式、演讲者备注、对比度与结构检查 |
| [`lineeks-frontend-design`](docs/skills/lineeks-frontend-design.md) | 为网页、落地页与产品界面提供主题、字体、布局、文案和反模板化视觉自检 |
| [`lineeks-theme-factory`](docs/skills/lineeks-theme-factory.md) | 创建、校验、预览并导出可复用配色与字体主题，输出 CSS / JSON design tokens |
| [`lineeks-pdf`](docs/skills/lineeks-pdf.md) | 检查、校验、创建简单 PDF，并提供合并/OCR/打样审阅的工作流与清单 |
| [`lineeks-canvas-design`](docs/skills/lineeks-canvas-design.md) | 从视觉哲学出发生成海报、封面与静态视觉作品；标准库生成 SVG，可选转换 PNG/PDF |

## 文档

- [安装说明](docs/install.md)
- [Agent 安装索引](docs/agent-install.md)
- [平台安装目录](docs/platforms.md)
- [命名规范](docs/naming.md)
- [贡献指南](CONTRIBUTING.md)
- [变更记录](CHANGELOG.md)

## 许可

[Apache-2.0](LICENSE)。
