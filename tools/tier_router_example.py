#!/usr/bin/env python3
"""
Four-tier LLM model router example (zero third-party dependencies).
Implements the 60/40 Vibe Coding cost-reduction strategy: route routine/batch tasks
to low-cost fast models, daily coding to balanced models, code review to Opus/Neon,
and hard debugging/architecture escalations to flagship reasoning models.

Works with any OpenAI-compatible multi-model gateway (default: https://jingtool.xyz/v1).

Usage:
  OPENAI_API_KEY="sk-your-api-key" python3 tools/tier_router_example.py \
    --tier l2_daily --prompt "Write a thread-safe LRU cache in Python."
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

DEFAULT_BASE_URL = "https://jingtool.xyz/v1"

# 2026 production 4-tier routing map
TIER_MODELS = {
    "l1_fast": "deepseek-flash",       # L1 (~30%): boilerplate, formatting, summaries, logs
    "l2_daily": "claude-sonnet-5-5",   # L2 (~40%): daily features, unit tests, single-file edits
    "l3_review": "claude-opus-5-5",    # L3 (~20%): orchestration, PR review, multi-file changes
    "l4_hard": "claude-fable-5-2",     # L4 (~10%): complex architecture & deep root-cause debugging
    "l2_openai": "gpt-6.2-sol",        # OpenAI balanced daily coding alternative
    "l4_openai": "gpt-6.2-astra",      # OpenAI flagship reasoning alternative
    "l2_gemini": "gemini-4-hydrogen",  # Google fast coding & agent alternative
    "l4_gemini": "gemini-4-carbon",    # Google flagship multimodal & reasoning alternative
}


def chat(prompt: str, tier: str, base_url: str, api_key: str, timeout: float = 120.0) -> str:
    if tier not in TIER_MODELS:
        raise ValueError(f"Unknown tier '{tier}'. Choose from: {', '.join(TIER_MODELS)}")
    model = TIER_MODELS[tier]
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        },
        ensure_ascii=False,
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "vibe-coding-tier-router/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Four-tier model router over any OpenAI-compatible gateway.")
    parser.add_argument("--tier", default="l2_daily", choices=list(TIER_MODELS.keys()))
    parser.add_argument("--prompt", required=True, help="Prompt text to send")
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL))
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("JINGTOOL_API_KEY") or ""
    if not api_key:
        print("Error: set OPENAI_API_KEY (or JINGTOOL_API_KEY) environment variable first.", file=sys.stderr)
        sys.exit(1)

    print(f"[Router] tier={args.tier} -> model={TIER_MODELS[args.tier]} via {args.base_url}", file=sys.stderr)
    output = chat(args.prompt, args.tier, args.base_url, api_key)
    print(output)


if __name__ == "__main__":
    main()
