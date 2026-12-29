# lineeks-gpt-image-2

通过 OpenAI 官方 Images API 调用 GPT-image-2 系列模型，一次生成一张 PNG；传 `--image` 时改走 `images/edits`，支持一张或多张参考图编辑，`--mask` 可做局部重绘。密钥只从本地 `config.json` 或 `OPENAI_API_KEY` 读取。

- 适用：点名 GPT-image-2 或要求 OpenAI 官方图片接口。
- 不适用：未指定模型或接口的普通画图请求。

完整说明见 [`SKILL.md`](../../skills/lineeks-gpt-image-2/SKILL.md)。

## 安装 Prompt

```text
安装 lineeks-gpt-image-2
```
