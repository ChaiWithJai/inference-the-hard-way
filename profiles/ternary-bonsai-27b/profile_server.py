#!/usr/bin/env python3
"""Profile an OpenAI compatible local server with standard library Python."""

from __future__ import annotations

import argparse
import json
import subprocess
import statistics
import threading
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


class ProcessMemoryMonitor:
    """Sample one process's resident memory while the profile is running."""

    def __init__(self, pid: int | None, interval_seconds: float = 0.05):
        self.pid = pid
        self.interval_seconds = interval_seconds
        self.samples_kib: list[int] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self.pid is None:
            return
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> dict:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
        return {
            "server_pid": self.pid,
            "memory_samples": len(self.samples_kib),
            "peak_server_rss_bytes": (
                max(self.samples_kib) * 1024 if self.samples_kib else None
            ),
        }

    def _run(self) -> None:
        while not self._stop.is_set():
            result = subprocess.run(
                ["ps", "-o", "rss=", "-p", str(self.pid)],
                capture_output=True,
                check=False,
                text=True,
            )
            try:
                self.samples_kib.append(int(result.stdout.strip()))
            except ValueError:
                pass
            self._stop.wait(self.interval_seconds)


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
    reasoning_parts = []
    content_parts = []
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
                delta = choice.get("delta", {})
                # mlx_lm.server uses ``reasoning`` while LM Studio follows the
                # newer OpenAI-compatible ``reasoning_content`` field.
                reasoning = delta.get("reasoning") or delta.get("reasoning_content")
                content = delta.get("content")
                if reasoning or content:
                    now = time.perf_counter()
                    if first_token_at is None:
                        first_token_at = now
                    token_events += 1
                    if reasoning:
                        reasoning_parts.append(reasoning)
                    if content:
                        content_parts.append(content)

    ended = time.perf_counter()
    ttft = first_token_at - started if first_token_at else None
    decode_seconds = ended - first_token_at if first_token_at else None
    completion_tokens = usage.get("completion_tokens")
    decode_rate = None
    if decode_seconds and completion_tokens and completion_tokens > 1:
        decode_rate = (completion_tokens - 1) / decode_seconds

    end_to_end_prompt_rate = None
    if ttft and usage.get("prompt_tokens"):
        end_to_end_prompt_rate = usage["prompt_tokens"] / ttft

    return {
        "time_to_first_token_seconds": ttft,
        "request_seconds": ended - started,
        "decode_seconds_after_first_token": decode_seconds,
        "decode_tokens_per_second": decode_rate,
        "end_to_end_prompt_tokens_per_second": end_to_end_prompt_rate,
        "prompt_rate_note": (
            "Prompt tokens divided by time to first token. This includes request, "
            "template, queue, prefill, and first-token overhead, so it is not the "
            "runtime's pure prompt-processing benchmark."
        ),
        "stream_content_events": token_events,
        "usage": usage,
        "reasoning_preview": "".join(reasoning_parts)[:240],
        "content_preview": "".join(content_parts)[:240],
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


def reasoning_budget_check(base_url: str, model: str) -> dict:
    """Show whether a small output budget leaves room for a final answer."""
    prompt = "What is 17 plus 25? Give only the number."
    checks = []
    for max_tokens in (16, 256):
        result = stream_once(base_url, model, prompt, max_tokens)
        checks.append(
            {
                "max_tokens": max_tokens,
                "completion_tokens": result["usage"].get("completion_tokens"),
                "reasoning_tokens": result["usage"]
                .get("completion_tokens_details", {})
                .get("reasoning_tokens"),
                "returned_final_content": bool(result["content_preview"].strip()),
                "reasoning_preview": result["reasoning_preview"],
                "content_preview": result["content_preview"],
            }
        )
    return {"prompt": prompt, "checks": checks}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    parser.add_argument("--model", default="prism-ml/Ternary-Bonsai-27B-mlx-2bit")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--server-pid", type=int)
    args = parser.parse_args()

    memory_monitor = ProcessMemoryMonitor(args.server_pid)
    memory_monitor.start()

    long_prompt = " ".join(
        [
            "Memory bandwidth limits batch one model decoding because each new token reads the weights."
        ]
        * 96
    )

    try:
        print(json.dumps({"phase": "warmup"}))
        warmup = stream_once(args.base_url, args.model, "Reply with the word ready.", 8)
        print(json.dumps({"warmup": warmup}, indent=2))

        runs = []
        for run_number in range(1, args.runs + 1):
            result = stream_once(
                args.base_url,
                args.model,
                f"Profile run {run_number}. "
                + long_prompt
                + "\n\nExplain the limit in a concise technical note.",
                128,
            )
            result["run"] = run_number
            runs.append(result)
            print(json.dumps({"generation_run": result}, indent=2))

        rates = [
            r["decode_tokens_per_second"]
            for r in runs
            if r["decode_tokens_per_second"]
        ]
        ttfts = [
            r["time_to_first_token_seconds"]
            for r in runs
            if r["time_to_first_token_seconds"]
        ]
        prompt_rates = [
            r["end_to_end_prompt_tokens_per_second"]
            for r in runs
            if r["end_to_end_prompt_tokens_per_second"]
        ]
        summary = {
            "runs": len(runs),
            "median_time_to_first_token_seconds": (
                statistics.median(ttfts) if ttfts else None
            ),
            "median_decode_tokens_per_second": (
                statistics.median(rates) if rates else None
            ),
            "median_end_to_end_prompt_tokens_per_second": (
                statistics.median(prompt_rates) if prompt_rates else None
            ),
        }
        print(json.dumps({"generation_summary": summary}, indent=2))
        tool_result = tool_call_check(args.base_url, args.model)
        print(json.dumps({"tool_call_check": tool_result}, indent=2))
        budget_result = reasoning_budget_check(args.base_url, args.model)
        print(json.dumps({"reasoning_budget_check": budget_result}, indent=2))
    finally:
        print(json.dumps({"server_memory": memory_monitor.stop()}, indent=2))


if __name__ == "__main__":
    main()
