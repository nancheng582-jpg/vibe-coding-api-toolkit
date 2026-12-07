# Vibe Coding 降本 60% 实战架构：四层模型路由、精简 Agent Harness 与 Claude Code / MCP 省 Token 完整方案

> 本文结合 Vibe Coding 社区 96+ 评论热议的“60% 常规任务分流法”、2026 年 12 月最新研究论文 `arXiv:2612.05657` 实测数据以及 Claude Code `Skills over MCP` 实践，给出一套不降代码质量却能将 AI 编程成本直接打掉 60% 的可落地工程架构。
> 在线原文：[https://jingtool.xyz/blog/vibe-coding-save-60-percent-tokens](https://jingtool.xyz/blog/vibe-coding-save-60-percent-tokens)

## 核心结论（TL;DR）

1. **60/40 模型分层路由**：把占日常工作量 60% 以上的模板代码、日志清洗、单测补全与常规改动交给高性价比模型，把旗舰高阶模型严格留给架构设计、代码审查与疑难排障。
2. **精简 Agent 外壳立省 2–3 倍（`arXiv:2612.05657`）**：实测证明同一模型换用工具定义更精简的 Agent 框架，成功率几乎一致，但费用可降低 **2.1 倍**；盲目开启子 Agent 甚至会让费用暴涨 **3 倍** 而无成功率收益。
3. **按需挂载 MCP + 统一网关路由器**：开启 `Skills over MCP` 避免大文件塞满上下文，用单一兼容端点（如 `https://jingtool.xyz/v1`）一套代码完成四层模型动态调度。

---

## 一、一线高频开发者的“四层模型编排金字塔”

把所有需求无脑丢给最贵旗舰模型（如 `claude-fable-5-2` 或 `gpt-6.2-astra`）是研发预算流失的最大原因。结合社区 96 条热评中的多套成熟实践，推荐按任务复杂度建立清晰四层路由：

| 层级与流量占比 | 典型开发任务 | 推荐模型（2026 最新官方 ID） | 成本与速度特征 |
| :--- | :--- | :--- | :--- |
| **L1：批处理与快任务（~30%）** | 日志解析、格式转换、Commit Message、字段映射、文档翻译 | `deepseek-flash`、`claude-haiku-5-5`、`gpt-6-luna`、`gemini-3.8-flash` | 极低单价、毫秒至秒级响应 |
| **L2：日常功能编码（~40%）** | 常规页面组件、CRUD 接口、单元测试、单文件重构 | `claude-sonnet-5-5`、`gpt-6.2-sol`、`gemini-4-hydrogen` | 质量与速度最佳平衡点 |
| **L3：编排与深度审查（~20%）** | 跨模块接口设计、PR 代码安全与逻辑 Review、复杂状态流规划 | `claude-opus-5-5`、`gemini-4-neon`、`deepseek-v4-pro` | 高逻辑一致性与强工具调用 |
| **L4：疑难攻关升级（~10%）** | 并发死锁、底层性能剖析、超大型遗留系统重构 | `claude-fable-5-2`、`gpt-6.2-astra`、`gemini-4-carbon` | 顶级推理上限，仅在 L2/L3 卡住时升级 |

---

## 二、论文 `arXiv:2612.05657` 揭示的隐藏账单：别把 Agent 框架堆太重

2026 年 12 月发布的研究论文 `arXiv:2612.05657` 在 SWE-bench Lite 与 Terminal-Bench 上对比了 8 款模型运行在 Claude Code、Codex 与极简外壳 Pi（仅保留 4 个核心工具）下的真实表现：

* **成功率几乎持平，但费用相差 2.1 倍**：以 Claude Fable 5 跑 Terminal-Bench 4.0 为例，重度外壳的花费是极简外壳 Pi 的 **2.1 倍**，两者任务通过率无统计学显著差异。
* **多余费用从哪来？** 每一轮请求都会重复发送冗长的 System Prompt 与几十个 MCP 工具的 JSON Schema 定义——**即使模型整场对话根本没调用那些工具，你依然要按输入 Token 为它们重复买单。**
* **无效子 Agent 费用翻 3 倍**：在 Terminal-Bench 2.0 测试中，为 Codex 打开子 Agent 功能让总体开销直接升至 **3 倍**，但最终解决率并未提升。

### 立刻能执行的 3 项减负动作
1. **清理全局常驻 MCP**：把不常用的 MCP Server 从全局配置移出，改为仅在特定项目目录下按需启用。
2. **启用 Skills over MCP**：在支持的客户端中优先将 PDF、电子表格、长日志直接交给 MCP 服务端流式处理，避免把上百 KB 原始文本灌进主模型上下文。
3. **定期运行 `/usage` 体检**：在 Claude Code 2.1.305+ 中运行 `/usage` 检查 Prompt Cache 命中率与异常消耗项，按 `f` 键应用官方推荐优化。

---

## 三、开箱即用的四层路由 Python 代码（单一网关无缝切换）

维护四家海外官方账号和四套 SDK 非常繁琐，使用统一 OpenAI 兼容网关（例如 `https://jingtool.xyz/v1`）后，只需一个 API Key 即可在代码里动态路由全部四层模型（完整可运行版本见本仓库 `tools/tier_router_example.py`）：

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url=os.environ.get("OPENAI_BASE_URL", "https://jingtool.xyz/v1"),
    api_key=os.environ["JINGTOOL_API_KEY"],
)

TIERS = {
    "l1_fast": "deepseek-flash",        # L1: 模板、清洗、摘要
    "l2_daily": "claude-sonnet-5-5",    # L2: 日常功能与单测
    "l3_review": "claude-opus-5-5",     # L3: 方案编排与 Code Review
    "l4_hard": "claude-fable-5-2",      # L4: 疑难攻关与深度架构
}

def run_task(prompt: str, tier: str = "l2_daily") -> str:
    resp = client.chat.completions.create(
        model=TIERS[tier],
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content
```

### 延伸阅读
* 完整在线模型列表：[https://jingtool.xyz/models](https://jingtool.xyz/models)
* 透明按量计费与省钱建议：[https://jingtool.xyz/pricing](https://jingtool.xyz/pricing)
* Codex CLI / OpenAI SDK 配置指南：[https://jingtool.xyz/guides/codex-cli](https://jingtool.xyz/guides/codex-cli)
