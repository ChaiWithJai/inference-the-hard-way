#!/usr/bin/env python3
"""Profile an OpenAI compatible local server with standard library Python."""

from __future__ import annotations

import argparse
import json
import statistics
import time
import urllib.request


def post_json(url: str, payload: dict, timeout: int = 600):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    return urllib.request.urlopen(request, timeout=timeout)


def stream_once(base_url: str, model: str, prompt: str, max_tokens: int) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    started = time.perf_counter()
    first_token_at = None
    token_events = 0
    text_parts = []
    usage = {}

    with post_json(f"{base_url}/chat/completions", payload) as response:
        for raw_line in response:
            line = raw_line.decode("utf-8", "replace").strip()
            if not line.startswith("data: "):
                continue
            body = line[6:]
            if body == "[DONE]":
                break
            event = json.loads(body)
            if event.get("usage"):
                usage = event["usage"]
            for choice in event.get("choices", []):
                content = choice.get("delta", {}).get("content")
                if content:
                    now = time.perf_counter()
                    if first_token_at is None:
                        first_token_at = now
                    token_events += 1
                    text_parts.append(content)

    ended = time.perf_counter()
    ttft = first_token_at - started if first_token_at else None
    decode_seconds = ended - first_token_at if first_token_at else None
    completion_tokens = usage.get("completion_tokens")
    decode_rate = None
    if decode_seconds and completion_tokens and completion_tokens > 1:
        decode_rate = (completion_tokens - 1) / decode_seconds

    prompt_rate = None
    if ttft and usage.get("prompt_tokens"):
        prompt_rate = usage["prompt_tokens"] / ttft

    return {
        "time_to_first_token_seconds": ttft,
        "request_seconds": ended - started,
        "decode_seconds_after_first_token": decode_seconds,
        "decode_tokens_per_second": decode_rate,
        "estimated_prompt_tokens_per_second": prompt_rate,
        "stream_content_events": token_events,
        "usage": usage,
        "text_preview": "".join(text_parts)[:240],
    }


def tool_call_check(base_url: str, model: str) -> dict:
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": "What is the weather in Lisbon? Use the tool."}
        ],
        "temperature": 0,
        "max_tokens": 256,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get current weather for a city",
                    "parameters": {
                        "type": "object",
                        "properties": {"city": {"type": "string"}},
                        "required": ["city"],
                    },
                },
            }
        ],
    }
    with post_json(f"{base_url}/chat/completions", payload) as response:
        body = json.load(response)
    message = body.get("choices", [{}])[0].get("message", {})
    calls = message.get("tool_calls") or []
    return {
        "passed": bool(calls),
        "finish_reason": body.get("choices", [{}])[0].get("finish_reason"),
        "tool_calls": calls,
        "content_preview": (message.get("content") or "")[:240],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    parser.add_argument("--model", default="prism-ml/Ternary-Bonsai-27B-mlx-2bit")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    long_prompt = " ".join(
        [
            "Memory bandwidth limits batch one model decoding because each new token reads the weights."
        ]
        * 96
    )

    print(json.dumps({"phase": "warmup"}))
    warmup = stream_once(args.base_url, args.model, "Reply with the word ready.", 8)
    print(json.dumps({"warmup": warmup}, indent=2))

    runs = []
    for run_number in range(1, args.runs + 1):
        result = stream_once(
            args.base_url,
            args.model,
            long_prompt + "\n\nExplain the limit in a concise technical note.",
            128,
        )
        result["run"] = run_number
        runs.append(result)
        print(json.dumps({"generation_run": result}, indent=2))

    rates = [r["decode_tokens_per_second"] for r in runs if r["decode_tokens_per_second"]]
    ttfts = [r["time_to_first_token_seconds"] for r in runs if r["time_to_first_token_seconds"]]
    summary = {
        "runs": len(runs),
        "median_time_to_first_token_seconds": statistics.median(ttfts) if ttfts else None,
        "median_decode_tokens_per_second": statistics.median(rates) if rates else None,
    }
    print(json.dumps({"generation_summary": summary}, indent=2))
    print(json.dumps({"tool_call_check": tool_call_check(args.base_url, args.model)}, indent=2))


if __name__ == "__main__":
    main()
