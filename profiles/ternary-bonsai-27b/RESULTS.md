# Local results

Status: complete for the LM Studio 0.4.19 MLX runtime.

The profile used a warm, already-loaded model and three distinct 1,466-token
prompts. The trace includes reasoning tokens as output tokens. LM Studio was
the only process serving this checkpoint during the recorded run.

## Test environment

| Measurement | Value | Trace |
|---|---|---|
| Machine | Apple M4 Pro MacBook Pro, 24 GB unified memory, macOS 26.5 | `traces/01-system.txt` |
| MLX model | `prism-ml/Ternary-Bonsai-27B-mlx-2bit`, revision `70f75f3ad081ab840a42f3304c02c27e7f89bfb7` | `traces/02-model-and-files.txt` |
| Model weight file | 8,490,785,104 bytes, SHA-256 `8acd4597893ea7004e2d7336c3cf6e3157b8896592bbcf066db004021e45846b` | `traces/02-model-and-files.txt` |
| Runtime | LM Studio 0.4.19+2, MLX runtime 1.10.0 | `traces/lm-studio-0.4.19-m4-pro.json` |
| LM Studio controlled reload | 9.03 seconds; runtime reported 7.94 GiB | `traces/06-lm-studio-load.txt` |

## Performance

| Measurement | Value | Trace |
|---|---|---|
| Median time to first token | 14.506 seconds | `traces/08-lm-studio-controlled-4k.json` |
| Median decode rate after first token | 21.55 tokens per second | `traces/08-lm-studio-controlled-4k.json` |
| Median end-to-end prompt throughput | 101.06 prompt tokens per second | `traces/08-lm-studio-controlled-4k.json` |
| Peak server resident memory | Not reported: LM Studio keeps MLX allocations outside a separately identifiable server process | `traces/08-lm-studio-controlled-4k.json` |

## Controlled repeat

The July 15 repeat used the same LM Studio server, 4K context, three distinct
1,466-token prompts, and 127 measured output tokens per prompt.

| Measurement | Value | Trace |
|---|---:|---|
| Median time to first token | 13.383 seconds | `traces/09-lm-studio-reasoning-budget.json` |
| Median decode rate after first token | 22.67 tokens per second | `traces/09-lm-studio-reasoning-budget.json` |
| Median end-to-end prompt throughput | 109.54 prompt tokens per second | `traces/09-lm-studio-reasoning-budget.json` |

The repeat is close to the earlier 21.55 token per second result. We keep both
traces because the difference is evidence of normal local runtime variation.

The prompt-throughput value divides prompt tokens by observed time to first
token. It includes HTTP, template, queue, prefill, and first-token overhead. It
is not the same measurement as `llama-bench pp512`.

## Capability checks

| Check | Result | Trace |
|---|---|---|
| Basic text generation | Passed through LM Studio CLI and OpenAI-compatible API | `traces/08-lm-studio-controlled-4k.json` |
| OpenAI style tool call | Passed; `get_weather({"city":"Lisbon"})`, finish reason `tool_calls` | `traces/08-lm-studio-controlled-4k.json` |
| 16-token reasoning budget | 15 reasoning tokens; no final content | `traces/09-lm-studio-reasoning-budget.json` |
| 256-token reasoning budget | 191 reasoning tokens; final answer `42` | `traces/09-lm-studio-reasoning-budget.json` |

## Interpretation

PrismML reports 18.0 decode tokens per second for its M4 Pro `llama.cpp`
Metal benchmark. This controlled LM Studio MLX profile measured 21.55 tokens per second,
but the two results use different runtimes and prompt shapes, so this is not a
controlled speedup claim.

Two earlier reruns produced median decode rates of 16.30 and 22.58 tokens per
second. The faster rerun reused cached prompt state, while the slower rerun
followed an implicit reload at an 8K context. The reported 21.55 result comes
from an explicit 4K reload. Each run began with different text so LM Studio
could not reuse the prompt cache. The spread is part of the result because
runtime state and memory pressure affect a 24 GB machine.

The model spent the full 128-token generation budget in reasoning on all three
profile prompts and returned no final content before the cap. Applications
must budget for reasoning tokens or explicitly verify that their runtime's
thinking-mode control works. The separate 256-token API check returned a final
answer, and the structured tool-call check passed.
