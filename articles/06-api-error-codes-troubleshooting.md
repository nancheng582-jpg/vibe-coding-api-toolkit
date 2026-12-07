# AI API 调用高频报错排查大全：401 / 403 / 404（重复 /v1）/ 429 / 502 / SSE 流式中断全解

> 面向使用 Claude Code、Codex CLI、Cursor、Cline、Roo Code、Cherry Studio、Dify 与 Python/Node OpenAI SDK 接入多模型统一 API 网关的开发者，汇总 90% 高频报错的根因与 10 秒 cURL 定位法。
> 在线速查版：[https://jingtool.xyz/guides/error-codes](https://jingtool.xyz/guides/error-codes)

## 核心结论（TL;DR）

90% 的自定义 API 接入报错来自三大问题：
1. **`404 Not Found`**：Base URL 多写或漏写了 `/v1`（最常见！Anthropic/Claude Code 填根域名 `https://jingtool.xyz`，OpenAI SDK/Cursor/Dify 填 `https://jingtool.xyz/v1`）。
2. **`401 / 403`**：API Key 复制带空格、认证请求头不匹配协议（`Bearer` vs `x-api-key`）、或令牌分组未授权对应模型。
3. **`429 / 502 / SSE 中断`**：突发高并发未做退避重试、长思考模型客户端超时设置过短（建议 120–300 秒）、或本地不稳定代理干扰长连接。

---

## 一、HTTP 状态码速查与修复对照表

| HTTP 状态码 | 常见报错关键词 | 最高频根因 | 立即可行的修复方法 |
| :--- | :--- | :--- | :--- |
| `400` | `Invalid request` / `context_length_exceeded` | 传了新模型已废弃的参数，或历史对话超过模型上下文上限 | 清理会话上下文或切至 1M 上下文模型（如 `claude-sonnet-5-5`、`deepseek-flash`），核对请求体字段 |
| `401` | `Unauthorized` / `Invalid API Key` | 密钥首尾多出空格、令牌被停用、或协议认证头用错 | 检查密钥；OpenAI 协议用 `Authorization: Bearer sk-...`，Anthropic 协议用 `x-api-key: sk-...` |
| `403` | `Forbidden` / `Model not allowed` | 当前 Key 所属分组未开放该 Model ID，或账户余额不足 | 登录控制台（如 `https://vip.jingtool.xyz`）核对余额与令牌模型白名单 |
| `404` | `Not Found` / `Invalid URL` | Base URL 拼成 `/v1/v1/messages` 或漏掉 `/v1` | Claude Code / Cline Anthropic 模式填 `https://jingtool.xyz`；OpenAI SDK / Cursor / Dify 填 `https://jingtool.xyz/v1` |
| `429` | `Rate limit exceeded` / `Too Many Requests` | 短时 RPM/TPM 并发过高或上游通道临时拥堵 | 客户端增加指数退避重试（Exponential Backoff），避免无间隔并发轰炸 |
| `502 / 504` | `Bad Gateway` / `Gateway Timeout` | 深度思考模型（如 `claude-fable-5-2`、`gpt-6.2-astra`）首字思考时间较长，触发客户端过短超时 | 强制开启 `stream: true` 流式输出，并将客户端 `timeout` 调大至 120–300 秒 |

---

## 二、10 秒隔离问题：脱离插件直接用 cURL 验证

很多 IDE 插件会隐藏服务端返回的真实 JSON 错误信息。打开终端执行以下两条最小命令，10 秒即可区分是“本地工具配置问题”还是“密钥/网关问题”：

```bash
# 1. 验证 OpenAI 协议连通性与当前 Key 可用模型列表
curl -i -sS "https://jingtool.xyz/v1/models" \
  -H "Authorization: Bearer sk-your-api-key" | head -n 30

# 2. 验证 OpenAI 协议最小对话（以 gpt-6.2-sol 为例）
curl -sS "https://jingtool.xyz/v1/chat/completions" \
  -H "Authorization: Bearer sk-your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-6.2-sol","messages":[{"role":"user","content":"ping"}],"max_tokens":16}'

# 3. 验证 Anthropic 原生协议最小对话（以 claude-sonnet-5-5 为例）
curl -sS "https://jingtool.xyz/v1/messages" \
  -H "x-api-key: sk-your-api-key" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-5-5","max_tokens":32,"messages":[{"role":"user","content":"Reply OK"}]}'
```

---

## 三、SSE 流式输出中途断流的 3 项排查

1. **检查本地代理/TUN 模式**：国内直连兼容网关时，如果本机同时开着劣质全局代理或频繁切换节点的 VPN，极易把长达数十秒的 SSE 连接中途重置。建议将网关主域名（如 `jingtool.xyz`）加入本地代理的 `DIRECT` 直连规则。
2. **核查客户端连接复用与超时**：在 Python `httpx` / `openai` 或 Node.js `fetch` 中显式设置 `timeout=180.0`，并为幂等任务加上断线重连逻辑。
3. **对照公开探针状态页**：访问 [https://jingtool.xyz/status](https://jingtool.xyz/status)（或拉取机器可读的 `/status.json`），交叉确认是本地网络波动还是服务端链路延迟。
