# Vibe Coding API Toolkit & 2026 AI 编程实战指南

[English Version (README_EN.md)](./README_EN.md)

面向 AI 编程开发者（Claude Code、Codex CLI、Cursor、Cline、Roo Code、Cherry Studio、Dify）的**零依赖实战工具集、最新模型配置模板与深度降本排坑文章库**。

本仓库整理自 2026 年底一线开发者社区高频痛点与工程实测，聚焦四件实际的事：
1. **2026 年 12 月最新主流大模型官方 API ID 速查**（Claude 5.5 / Fable 5.2、GPT-6.2 Astra / Sol、Gemini 4 Carbon / Neon / Hydrogen、DeepSeek V4 Pro / Flash）。
2. **订阅制 vs 按量 API 真实成本分析、Prompt Cache 失效避坑与四层模型分层降本 60% 实战**。
3. **两个纯 Python 3 标准库工具脚本**：通用 API 网关延迟/TTFT 测速基准与四层模型路由器。
4. **主流客户端复制即用的配置模板**与高频报错（401 / 403 / 404 / 429 / 502 / SSE 断流）定位手册。

---

## 一、深度实战文章目录（`articles/`）

| # | 文章标题 | 核心主题 | 在线版本 |
| :--- | :--- | :--- | :--- |
| 01 | [2026 年底 AI 编程订阅限额缩水实录：Claude Ultra、Google AI Ultra、ChatGPT Pro 与按量 API 真实成本对比](./articles/01-ai-coding-subscription-vs-api-2026.md) | SemiAnalysis \$200 订阅等值对比、大厂限额缩水 25%–40% 与备灾决策矩阵 | [在线阅读](https://jingtool.xyz/blog/ai-coding-subscription-vs-api-2026) |
| 02 | [为什么你的 AI 编程周额度总在周三就见底？CLI `--agent` 4 倍消耗与 Prompt Cache 失效全解析](./articles/02-ai-agent-quota-traps-prompt-cache.md) | 自定义 Agent 4 倍消耗机制、切换推理深度打穿缓存实测与 5 条省额铁律 | [在线阅读](https://jingtool.xyz/blog/ai-agent-quota-traps-prompt-cache) |
| 03 | [Vibe Coding 降本 60% 实战架构：四层模型路由、精简 Agent Harness 与 Claude Code / MCP 省 Token 方案](./articles/03-vibe-coding-save-60-percent-tokens.md) | 60/40 分层路由、`arXiv:2612.05657` 精简外壳论文与 Skills over MCP | [在线阅读](https://jingtool.xyz/blog/vibe-coding-save-60-percent-tokens) |
| 04 | [Qwen4-35B-A3B 开源爆火：本地 6GB 显存/16GB 内存部署 vs 云端旗舰 API 怎么混合搭配最划算？](./articles/04-qwen4-35b-a3b-local-vs-cloud-api.md) | 本地 3B 激活 MoE 能力边界与本地 + 云端双路由配置 | [在线阅读](https://jingtool.xyz/blog/qwen4-35b-a3b-local-vs-cloud-api) |
| 05 | [AI Agent 工程化落地必备：Firecrawl Local 网页转 Markdown 与 Claude Code 后量子 TLS 安全审计实战](./articles/05-ai-agent-scraping-and-security-audit.md) | 本地免费网页转 Markdown、GEO `llms.txt` 与只读 PQC 安全体检 | [在线阅读](https://jingtool.xyz/blog/ai-agent-scraping-and-security-audit) |
| 06 | [AI API 调用高频报错排查大全：401 / 403 / 404（重复 `/v1`）/ 429 / 502 / SSE 断流全解](./articles/06-api-error-codes-troubleshooting.md) | 90% 常见报错对照表与 10 秒 cURL 隔离定位命令 | [在线阅读](https://jingtool.xyz/guides/error-codes) |

---

## 二、2026 年最新主流旗舰模型 API ID 速查

| 厂商系列 | 最新官方 Model ID | 兼容协议 | 推荐工程定位 |
| :--- | :--- | :--- | :--- |
| **Anthropic Claude 5** | `claude-fable-5-2` / `claude-opus-5-5` / `claude-sonnet-5-5` / `claude-haiku-5-5` | Anthropic / OpenAI 兼容 | 全系 1M 上下文（128K 输出），覆盖旗舰攻关、主力编码到极速子 Agent |
| **OpenAI GPT-6.2 / 6** | `gpt-6.2-astra` / `gpt-6.2-sol` / `gpt-6-luna` | OpenAI Responses / Chat | 跨服务复杂编码、日常专业开发与高吞吐批处理 |
| **Google Gemini 4 / 3.8** | `gemini-4-carbon` / `gemini-4-neon` / `gemini-4-hydrogen` / `gemini-3.8-flash` | Gemini 原生 / OpenAI 兼容 | 深度多模态、复杂工程分析、高速编码与高性价比推理 |
| **DeepSeek V4 / V4.1** | `deepseek-v4-pro` / `deepseek-flash` | OpenAI / Anthropic 兼容 | 1M 上下文（最高 384K 输出），中文强推理与高性价比 MoE |

完整持续维护清单与实时查询命令见：[https://jingtool.xyz/models](https://jingtool.xyz/models)（纯 Markdown 版：[models.md](https://jingtool.xyz/models.md)）。

---

## 三、零依赖实用脚本（`tools/`）

所有脚本均仅使用 Python 3 标准库，无需安装任何第三方依赖包，支持任意 OpenAI / Anthropic 兼容端点（默认使用演示网关 `https://jingtool.xyz`，可通过 `--base-url` 自由替换）。

### 1. API 网关连通性与流式 TTFT 延迟测速工具
```bash
# 基础连通性与延迟基准（无需 API Key）
python3 tools/api_latency_bench.py --base-url https://jingtool.xyz --runs 5

# 完整流式首字延迟（TTFT）实测
API_KEY="sk-your-api-key" python3 tools/api_latency_bench.py \
  --base-url https://jingtool.xyz --model gpt-6.2-sol --runs 3
```

### 2. 四层模型分层路由脚本
```bash
OPENAI_API_KEY="sk-your-api-key" python3 tools/tier_router_example.py \
  --tier l2_daily \
  --prompt "用 Python 实现一个带 TTL 的线程安全 LRU 缓存"
```
可选层级：`l1_fast` (`deepseek-flash`)、`l2_daily` (`claude-sonnet-5-5`)、`l3_review` (`claude-opus-5-5`)、`l4_hard` (`claude-fable-5-2`)、`l2_openai` (`gpt-6.2-sol`)、`l4_openai` (`gpt-6.2-astra`)、`l2_gemini` (`gemini-4-hydrogen`)、`l4_gemini` (`gemini-4-carbon`)。

---

## 四、开箱即用的客户端配置模板（`configs/`）

* [configs/claude-code-settings.json](./configs/claude-code-settings.json)：Claude Code `~/.claude/settings.json` 配置模板（注意 `ANTHROPIC_BASE_URL` 末尾**不要**加 `/v1`）。
* [configs/codex-config.toml](./configs/codex-config.toml)：Codex CLI `~/.codex/config.toml` 配置模板（OpenAI Responses 协议）。
* [configs/cline-roo-hybrid-guide.md](./configs/cline-roo-hybrid-guide.md)：Cline / Roo Code / Cherry Studio 本地 `Qwen4-35B-A3B` + 云端旗舰混合双路由配置表。

---

## 五、在线参考资源与 AI Agent 索引

* 多模型统一网关演示与文档站：[https://jingtool.xyz](https://jingtool.xyz)
* 国内（北京节点）实时可用率与延迟看板：[https://jingtool.xyz/status](https://jingtool.xyz/status)（JSON：`https://jingtool.xyz/status.json`）
* 面向 AI 编程助手与搜索 Agent 的标准索引：[https://jingtool.xyz/llms.txt](https://jingtool.xyz/llms.txt) | [llms-full.txt](https://jingtool.xyz/llms-full.txt)

## License

[MIT License](./LICENSE)
