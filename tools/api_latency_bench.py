#!/usr/bin/env python3
"""
Zero-dependency OpenAI / Anthropic compatible API gateway latency & health benchmark.
Measures endpoint reachability, average latency, P95 latency, and optional live TTFT
(time-to-first-token) for streaming chat completions.

Works with any OpenAI-compatible or Anthropic-compatible gateway (default demo: https://jingtool.xyz).

Usage:
  # 1. Basic reachability & latency check (no API key needed)
  python3 tools/api_latency_bench.py --base-url https://jingtool.xyz --runs 5

  # 2. Full authenticated streaming TTFT benchmark
  API_KEY="sk-your-api-key" python3 tools/api_latency_bench.py \
    --base-url https://jingtool.xyz --model gpt-6.2-sol --runs 3
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import urllib.error
import urllib.request


def bench_get(url: str, headers: dict[str, str], timeout: float) -> tuple[int, int]:
    req = urllib.request.Request(url, headers=headers, method="GET")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = resp.getcode()
            resp.read(512)
            return code, int((time.perf_counter() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return int(e.code), int((time.perf_counter() - t0) * 1000)
    except Exception:
        return 0, int((time.perf_counter() - t0) * 1000)


def bench_stream_ttft(base_url: str, api_key: str, model: str, timeout: float) -> tuple[int, int, int]:
    """Send a minimal streaming OpenAI chat completion and measure (http_code, ttft_ms, total_ms)."""
    url = f"{base_url.rstrip('/')}/v1/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "stream": True,
            "max_tokens": 16,
            "messages": [{"role": "user", "content": "Reply with OK."}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "vibe-coding-api-toolkit/1.0",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    ttft_ms = -1
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = resp.getcode()
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if line.startswith("data:") and ttft_ms < 0:
                    ttft_ms = int((time.perf_counter() - t0) * 1000)
                if line == "data: [DONE]":
                    break
            total_ms = int((time.perf_counter() - t0) * 1000)
            return code, (ttft_ms if ttft_ms >= 0 else total_ms), total_ms
    except urllib.error.HTTPError as e:
        total_ms = int((time.perf_counter() - t0) * 1000)
        return int(e.code), -1, total_ms
    except Exception:
        total_ms = int((time.perf_counter() - t0) * 1000)
        return 0, -1, total_ms


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark latency and TTFT of any OpenAI/Anthropic compatible API gateway.")
    parser.add_argument("--base-url", default="https://jingtool.xyz", help="Gateway root URL without trailing /v1")
    parser.add_argument("--model", default="", help="Optional model ID for live streaming TTFT test (requires API_KEY)")
    parser.add_argument("--runs", type=int, default=5, help="Number of probe iterations")
    parser.add_argument("--timeout", type=float, default=30.0, help="Per-request timeout in seconds")
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    api_key = os.environ.get("API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
    headers = {"User-Agent": "vibe-coding-api-toolkit/1.0"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    models_url = f"{base}/v1/models"
    print(f"Benchmark target : {models_url}")
    print(f"Iterations       : {args.runs}")
    print("-" * 56)

    latencies: list[int] = []
    codes: list[int] = []
    for i in range(1, args.runs + 1):
        code, ms = bench_get(models_url, headers, args.timeout)
        codes.append(code)
        if code > 0:
            latencies.append(ms)
        print(f"Run {i}/{args.runs}: HTTP {code:<3} | {ms} ms")

    if latencies:
        avg_ms = int(statistics.mean(latencies))
        p95_idx = min(len(latencies) - 1, int(len(latencies) * 0.95))
        p95_ms = sorted(latencies)[p95_idx]
        print("-" * 56)
        print(f"Summary /v1/models -> reachable={len(latencies)}/{args.runs}, avg={avg_ms} ms, min={min(latencies)} ms, p95={p95_ms} ms")
    else:
        print("All /v1/models probes failed to connect.")

    if args.model:
        if not api_key:
            print("\n[SKIP TTFT] Set API_KEY (or OPENAI_API_KEY) env var to run live streaming TTFT benchmark.")
            return
        print(f"\nStreaming TTFT test -> model={args.model}")
        print("-" * 56)
        ttfts: list[int] = []
        for i in range(1, args.runs + 1):
            code, ttft, total = bench_stream_ttft(base, api_key, args.model, args.timeout)
            if ttft > 0:
                ttfts.append(ttft)
            print(f"Stream {i}/{args.runs}: HTTP {code:<3} | TTFT={ttft} ms | Total={total} ms")
        if ttfts:
            print("-" * 56)
            print(f"Summary TTFT -> avg={int(statistics.mean(ttfts))} ms, min={min(ttfts)} ms, max={max(ttfts)} ms")


if __name__ == "__main__":
    main()
