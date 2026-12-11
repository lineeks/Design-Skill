# lineeks-canvas-design

从一段视觉哲学出发，生成海报、封面、活动视觉等单页静态作品；脚本用标准库生成确定性 SVG，并可在配置转换器后输出 PNG/PDF。

- **何时使用**：用户要海报、封面、活动主视觉或抽象艺术单页。
- **不用于**：UI 页面、幻灯片，或点名图像模型出图。
- **依赖**：Python 3；默认交付 SVG，PNG/PDF 需要宿主转换器。正文为英文且平台中立。

正文见 [`SKILL.md`](../../skills/lineeks-canvas-design/SKILL.md)。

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

1. 先写 4–6 段视觉哲学，再推导隐藏的概念线索。
2. 按 `references/canvas-spec.md` 写 JSON spec。
3. 生成：`python scripts/create_canvas.py --spec poster.json --output outputs/poster.svg`
4. 如已配置 `converter`，加 `--convert` 输出 PNG/PDF。
5. 第二轮只精炼现有构图：减元素、收间距、统一色板，然后重新生成。

同一份 spec 与 seed 会生成同一张图；没有渲染器时必须明确说明只交付 SVG。
