# 为什么你的 AI 编程周额度总在周三就见底？CLI --agent 4 倍消耗与 Prompt Cache 失效全解析

> 本文整合自 Vibe Coding 社区 250+ 条高赞讨论（含单帖 131 条评论的 CLI 代理 4 倍消耗实测与 Google AI 论坛遥测数据），拆解现代 AI 编程工具隐形烧光额度与 Token 的底层机制，并给出 5 条立刻省下 50%–75% 消耗的工程铁律。
> 在线原文与持续更新：[https://jingtool.xyz/blog/ai-agent-quota-traps-prompt-cache](https://jingtool.xyz/blog/ai-agent-quota-traps-prompt-cache)

## 核心结论（TL;DR）

1. **隐形黑洞一（Agent 后台上下文放大）**：在 Antigravity CLI 1.5.17 / 1.5.18 对照实测中，启用 `--agent` 自定义代理、插件代理及子 Agent 后，每 Token 对 5 小时与每周额度的实际消耗高达普通模式的 **4 倍**。
2. **隐形黑洞二（Prompt Cache 击穿）**：在 `gemini-4-carbon` / `gemini-4-neon` 长会话中途切换推理深度（Medium / High / XHigh），7 次遥测中有 **6 次触发 100% 缓存失效**；一次 458K Token 的长上下文无缓存直算直接多花约 **\$1.37**。
3. **止血核心**：会话开始前锁定模型与推理深度、单模块任务结束后及时清理上下文、非必要不派发多层子 Agent、持续盯紧缓存命中率，并使用完整透传 Prompt Caching 的原生协议端点。

---

## 一、为什么看起来没问几句话，额度却像漏水一样掉？

现代 AI 编程工具（Claude Code、Antigravity CLI、Cline、Roo Code、Codex CLI）都不是普通的“一问一答聊天框”，而是**多轮自主循环执行的 Agent**。

当你输入一句“帮我修一下订单超时退款的并发 Bug”后，后台实际发生的是：
1. 读取项目目录树与 `README` / 配置文件；
2. 连续执行 5–10 次文件搜索与源码读取；
3. 修改代码并运行测试套件；
4. 读取冗长的报错堆栈，再读相关联的 3 个文件继续修复。

**最关键的计费事实是：第 15 轮工具调用时，客户端必须把前面 14 轮读过的所有文件内容、终端输出和工具描述全部重新打包发给大模型。**
如果此时你还开启了自定义 `--agent` 或同时挂载了多个子 Agent，每个子 Agent 都会独立重放一遍庞大上下文，再叠加平台对后台代理模式的权重系数，出现 **4 倍额度消耗** 一点都不奇怪。

---

## 二、Prompt Cache 失效：一秒多烧 \$1.37 的真实案例

Prompt Caching 是 2026 年所有重度 Vibe Coder 省钱的命脉——命中缓存的输入 Token 单价往往只有未命中全价的 **10%–25%**。

但 Prompt Caching 对请求前缀（System Prompt + 工具列表 + 推理配置 + 历史消息）要求严格的**前缀一致性**。根据 Google AI 论坛披露的遥测实测，在长会话中途切换 `gemini-4-carbon` / `gemini-4-neon` 的思考深度（如从 Medium 切到 High 或 XHigh），**6/7 场景下会直接让整段历史缓存全部作废**，原本几美分的续问瞬间变成按全价重算 458K 输入 Token，单次多花约 \$1.37。

同理，以下 3 个习惯性操作几乎必然打穿你的 Prompt Cache：
* 在长会话中途反复切换思考深度（Effort / Thinking Level）；
* 在长对话中途临时开关 MCP Server，改变了注入给模型的工具 JSON Schema 列表；
* 在同一条超长上下文中来回切换不同模型（例如从 `claude-sonnet-5-5` 切到 `claude-fable-5-2` 后继续追加提问）。

---

## 三、5 条立刻见效的工程省额度铁律

| 编号 | 实操铁律 | 具体执行动作 | 预期收益 |
| :--- | :--- | :--- | :--- |
| 1 | **会话前锁定推理深度与模型** | 简单任务一开始就用中档/轻量模型，复杂任务一开始就锁定高档位，中途不来回切换 | 保住 80%+ Prompt Cache 命中率，节省 60%–85% 输入消耗 |
| 2 | **一个需求一个干净会话** | 完成一个功能或修复一个 Bug 后，立刻执行 `/clear` 或新开会话，绝不把旧终端报错带入新任务 | 斩断上下文滚雪球膨胀，减少 40%+ 冗余输入 |
| 3 | **克制使用自定义子 Agent** | 单文件改动、常规重构直接主线程执行；只有多目录并行调研或大重构隔离时才启用子 Agent | 避开 2x–4x 重复上下文与代理权重消耗 |
| 4 | **打开实时上下文与缓存监控** | Antigravity 2.38+ 在 Settings 开启上下文/配额状态条；Claude Code 2.1.305+ 常用 `/usage` 查看 Prompt cache 命中率并按 `f` 一键优化 | 第一时间捕获异常烧钱操作 |
| 5 | **确认网关完整透传 Cache Control** | 在 Claude Code、Cline、Roo Code 中接入支持 Anthropic 原生协议的端点（如 `https://jingtool.xyz`），并核对控制台单次请求的缓存命中 Token 明细 | 避免低质中转剥离缓存头导致暗中多付全价 |

---

## 四、用透明日志把“黑盒额度”变成“白盒账单”

许多包月工具只给一条模糊的“剩余百分比进度条”，你根本不知道哪一步吞掉了 20% 周额度。使用按量统一 API 网关（如 [https://vip.jingtool.xyz](https://vip.jingtool.xyz) 控制台 + 主域名 `https://jingtool.xyz`）配合原生协议调用 `claude-opus-5-5`、`claude-sonnet-5-5` 或 `gemini-4-carbon`，每一笔请求的输入、缓存命中、输出 Token 全部清晰可查，结合 [Claude Code 接入教程](https://jingtool.xyz/guides/claude-code) 与 [报错排查大全](https://jingtool.xyz/guides/error-codes) 即可彻底告别“莫名其妙见底”。
