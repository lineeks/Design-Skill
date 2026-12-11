# lineeks-frontend-design

给 UI / 网页视觉设计提供判断框架：先定主题、色彩、字体、布局与文案，再做反模板化自检，适合落地页、后台、产品界面重设计与视觉方向探索。

- **何时使用**：用户要新建或改造网页、落地页、仪表盘、产品界面，并需要视觉方向、排版、布局或文案决策。
- **不用于**：单纯生成图片或制作幻灯片；分别交给出图 Skill 与 PPT Skill。
- **依赖**：无脚本、无第三方包；正文为英文且平台中立。

正文见 [`SKILL.md`](../../skills/lineeks-frontend-design/SKILL.md)。

## 安装

先克隆仓库：

```powershell
git clone --depth 1 https://github.com/lineeks/Lineeks-Design-Skill.git
cd Lineeks-Design-Skill
```

安装脚本会复制 `skills/lineeks-frontend-design/`，不改写正文、不追加平台附录：

```powershell
.\tools\install.ps1 -Agent claude   # 或 codex / workbuddy / doubao / all
```

```bash
./tools/install.sh claude           # 或 codex / workbuddy / all
```

安装位置：`~/.claude/skills/lineeks-frontend-design`（Codex / WorkBuddy 同理，豆包见 `docs/platforms.md`）。

## 使用方式

把需求连同页面类型、目标用户、核心动作和约束一起发给 Agent。它会先产出简短设计计划，检查是否像通用模板，再进入实现，并在交付前检查响应式、键盘焦点、动效偏好与对比度。

如果页面只是“做得好看一点”，Agent 会先提出一个具体的主题、受众与主要任务假设并请你确认。
