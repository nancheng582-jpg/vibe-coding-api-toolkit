# Vibe Coding API Toolkit & 2026 LLM Coding Field Guide

[中文主版 (README.md)](./README.md)

A zero-dependency Python toolkit, client configuration collection, and deep technical guide for AI coding workflows (**Claude Code**, **Codex CLI**, **Cursor**, **Cline**, **Roo Code**, **Cherry Studio**, and **Dify**).

## What Is Inside

1. **Zero-Dependency Benchmark & Routing Scripts (`tools/`)**:
   * `tools/api_latency_bench.py`: Measure endpoint reachability, average/P95 latency, and live streaming TTFT (Time-to-First-Token) against any OpenAI-compatible or Anthropic-compatible gateway.
   * `tools/tier_router_example.py`: Four-tier cost-saving model router (`L1 fast -> L2 daily -> L3 review -> L4 escalation`) using Python 3 stdlib only.
2. **Ready-to-Use Client Templates (`configs/`)**:
   * `configs/claude-code-settings.json`: Anthropic native endpoint template for Claude Code (`ANTHROPIC_BASE_URL` without trailing `/v1`).
   * `configs/codex-config.toml`: Codex CLI `responses` wire API template.
   * `configs/cline-roo-hybrid-guide.md`: Hybrid routing setup combining local `Qwen4-35B-A3B` with cloud flagship APIs.
3. **2026 In-Depth Technical Guides (`articles/`, in Chinese with universal code snippets & tables)**:
   * Subscription vs. pay-as-you-go API real cost analysis (SemiAnalysis \$200 tier benchmarks & late-2026 quota cuts).
   * Why weekly coding quotas drain fast: CLI `--agent` 4x token multiplier & Prompt Cache invalidation when toggling reasoning effort mid-session.
   * Cutting Vibe Coding token costs by 60%: four-tier routing, lean agent harnesses (`arXiv:2612.05657`), and `Skills over MCP`.
   * Local `Qwen4-35B-A3B` (6GB VRAM / 16GB RAM) vs. cloud flagship models hybrid architecture.
   * `Firecrawl Local` HTML-to-Markdown pipelines, `llms.txt` for AI agents, and read-only post-quantum TLS (`X25519MLKEM768`) security audits.
   * Complete API error code troubleshooting (`401`, `403`, `404` duplicate `/v1`, `429`, `502/504`, SSE disconnects).

## Quick Start

```bash
# Benchmark latency against any OpenAI/Anthropic compatible gateway
python3 tools/api_latency_bench.py --base-url https://jingtool.xyz --runs 5

# Run the 4-tier model router
OPENAI_API_KEY="sk-your-api-key" python3 tools/tier_router_example.py \
  --tier l2_daily --prompt "Explain TCP BBR in 3 concise bullet points."
```

## 2026 Flagship API Model Reference

| Provider | Current Official Model IDs | Recommended Role |
| :--- | :--- | :--- |
| Anthropic Claude 5 | `claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5` | 1M context coding agents, code review, and low-latency subagents |
| OpenAI GPT-6.2 / 6 | `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6-luna` | Multi-service engineering, daily coding, and batch automation |
| Google Gemini 4 / 3.8 | `gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-3.8-flash` | Deep multimodal reasoning, analytical workflows, and fast coding |
| DeepSeek V4 / V4.1 | `deepseek-v4-pro`, `deepseek-flash` | 1M context reasoning and cost-efficient MoE tasks |

## Live Reference Docs & Agent Discovery

* Online Documentation & Gateway Reference: [https://jingtool.xyz](https://jingtool.xyz)
* Up-to-Date Model Matrix: [https://jingtool.xyz/models](https://jingtool.xyz/models) ([models.md](https://jingtool.xyz/models.md))
* Live Beijing Direct-Access Latency Status: [https://jingtool.xyz/status](https://jingtool.xyz/status) ([status.json](https://jingtool.xyz/status.json))
* Machine-Readable Agent Index: [https://jingtool.xyz/llms.txt](https://jingtool.xyz/llms.txt) | [llms-full.txt](https://jingtool.xyz/llms-full.txt)

## License

[MIT License](./LICENSE)
