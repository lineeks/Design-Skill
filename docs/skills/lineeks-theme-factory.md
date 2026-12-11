# lineeks-theme-factory

创建、校验、预览与导出可复用的配色和字体主题，适用于幻灯片、网页、文档等多种交付物。内置 10 套主题，并用标准库脚本输出 CSS / JSON tokens。

- **何时使用**：用户要主题、色板、字体搭配、设计 token，或跨多个交付物保持视觉一致。
- **不用于**：生成图片、编辑单个文件的布局细节。
- **依赖**：Python 3，无第三方包；正文为英文且平台中立。

正文见 [`SKILL.md`](../../skills/lineeks-theme-factory/SKILL.md)。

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

1. 列出主题：`python scripts/theme_cli.py list`
2. 生成预览：`python scripts/theme_cli.py preview --output outputs/theme-showcase.html`
3. 校验主题：`python scripts/theme_cli.py validate <theme.json>`
4. 导出 token：`python scripts/theme_cli.py export <theme.json> --format css --output outputs/tokens.css`

内置主题在 `assets/themes/`，校验规则见 `references/theme-schema.md`。预览和 token 文件只放在输出目录，不提交进 Skill。
