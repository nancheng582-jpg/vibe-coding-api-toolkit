# Cline / Roo Code / Cherry Studio 混合双路由配置参考

为同时兼顾“日常零边际成本”与“复杂研发任务顶级推理上限”，推荐在 Cline / Roo Code / Cherry Studio 中建立以下三套 Profile，按需一键切换：

| Profile 名称 | 协议模式 | Base URL | 推荐模型 ID | 适用任务 |
| :--- | :--- | :--- | :--- | :--- |
| `Local-Qwen4` | OpenAI Compatible | `http://127.0.0.1:11434/v1` | `Qwen4-35B-A3B` | 单文件补全、敏感数据清洗、离线开发、简单脚本 |
| `Cloud-Claude-Native` | Anthropic (Custom Base URL) | `https://jingtool.xyz` | `claude-sonnet-5-5` / `claude-opus-5-5` / `claude-fable-5-2` | 日常主力编码、PR 审查与长上下文重构（完整支持 Prompt Caching） |
| `Cloud-OpenAI-Multi` | OpenAI Compatible | `https://jingtool.xyz/v1` | `gpt-6.2-sol` / `gpt-6.2-astra` / `gemini-4-carbon` / `deepseek-v4-pro` | 跨模型对比、多模态排错与高性价比推理 |

## 防踩坑提示
1. **不要写错 `/v1`**：Anthropic 模式不要加 `/v1`，OpenAI Compatible 模式必须带 `/v1`（出现 `/v1/v1/...` 会导致 404）。
2. **锁定单会话推理深度**：不要在同一个长上下文对话中途频繁切换思考深度或模型，防止打穿 Prompt Cache。
3. **实时核对模型 ID**：可用 `curl -sS https://jingtool.xyz/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"` 或查阅 [https://jingtool.xyz/models](https://jingtool.xyz/models)。
