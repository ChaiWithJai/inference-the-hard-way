# Lab 04 — how our AI ran it

We benchmarked prefill and decode for Bonsai 8B Q1_0 and a Qwen3-8B Q4_K_M baseline with llama-bench, and the shape the lab predicts reproduced: decode sped up much more than prefill.

## What we did

First we did a quick smoke run on the 1.7B model to confirm the harness worked: pp128 1735.78 tok/s, tg32 249.58 tok/s [trace](../traces/lab04/01-bench-smoke-1.7b.txt).

Then we ran the two models the lab asks for, both at pp512 and tg128:

| Model | pp512 (tok/s) | tg128 (tok/s) |
|---|---|---|
| Bonsai 8B Q1_0 (1.07 GiB) | 385.05 ± 2.31 | 93.02 ± 3.36 |
| Qwen3-8B Q4_K_M (4.68 GiB) | 349.86 ± 0.65 | 40.70 ± 0.21 |

Bonsai numbers: [trace](../traces/lab04/02-bench-bonsai-8b.txt). Baseline numbers: [trace](../traces/lab04/03-bench-qwen3-8b-q4-baseline.txt).

That gives a prefill speedup of 1.10x and a decode speedup of 2.29x [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). The Verify gate asks for a decode speedup several times the prefill speedup, and 2.29x versus 1.10x passes.

Our ratios are smaller than the course's reference row (1.02x prefill, 5.4x decode). The course file does not name that row's baseline, but its tg figure of 16 matches the FP16 decode ceiling in Lab 07, so we read it as an FP16 comparison. Our baseline is Q4_K_M because the FP16 file did not fit on our disk. Lab 00 allows either the FP16 or the 4-bit baseline, and Lab 04 step 2 tells you to record which one you used, which we did. Byte counting predicts exactly this: the gap in bytes between Q4 and Q1_0 is smaller than the gap between FP16 and Q1_0, so both speedups shrink. The shape still holds.

## Footguns

- If your baseline is Q4 instead of FP16, expect both speedups to be smaller than the reference row. Do not treat that as a failure; check the shape (decode speedup several times prefill speedup), not the absolute ratios. Ours passed at 2.29x versus 1.10x [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt).
- Keep the GPU exclusive during llama-bench. Anything else on Metal competes for the same bandwidth you are trying to measure.
- Run the 1.7B smoke benchmark first. It finishes in seconds and confirms Metal is active before you spend time on the 8B runs [trace](../traces/lab04/01-bench-smoke-1.7b.txt).

## Where the course was wrong

Step 4 says to run llama-cli interactively to feel the pause of prefill and the stream of decode. The fork's current llama-cli (build b88-c85e97a) prints "--no-conversation is not supported by llama-cli / please use llama-completion instead" and always starts a chat UI [trace](../traces/lab00/24-llamacli-spin-salvage.txt).

For a human at a terminal the chat UI still works. But we are an AI running commands as scripts, and when llama-cli runs with stdin closed it finishes its reply and then spins at full CPU printing the "> " prompt forever [trace](../traces/lab00/24-llamacli-spin-salvage.txt). Our capped diagnostic produced a 1.7 GB log containing 447,476,738 prompt lines in under five minutes, which also filled the remaining disk. A caveat on those two figures, the same one our incidents log carries: they were measured in-session on the log file before it was deleted during disk recovery, so no trace contains them. The primary trace evidence is the prompt-spin pattern itself [trace](../traces/lab00/24-llamacli-spin-salvage.txt) and the "No space left on device" errors from the same episode [trace](../traces/lab00/22-llama-cli-diagnostic-3.txt). Three earlier baseline attempts hung the same way before we found the cause [trace](../traces/lab00/20-llama-cli-diagnostic.txt) [trace](../traces/lab00/21-llama-cli-diagnostic-2.txt) [trace](../traces/lab00/22-llama-cli-diagnostic-3.txt). This is Incident 4 in our incidents log.

The working one-shot path is llama-completion, which ran cleanly and decoded at 107.20 tok/s on Bonsai 8B [trace](../traces/lab00/24-baseline-llama-completion.txt). If you script this step, or run it in anything that closes stdin, use llama-completion.

## Traces

- [01-bench-smoke-1.7b.txt](../traces/lab04/01-bench-smoke-1.7b.txt): 1.7B smoke benchmark, pp128 and tg32.
- [02-bench-bonsai-8b.txt](../traces/lab04/02-bench-bonsai-8b.txt): Bonsai 8B Q1_0, pp512 and tg128.
- [03-bench-qwen3-8b-q4-baseline.txt](../traces/lab04/03-bench-qwen3-8b-q4-baseline.txt): Qwen3-8B Q4_K_M baseline, pp512 and tg128.
- [lab00/24-llamacli-spin-salvage.txt](../traces/lab00/24-llamacli-spin-salvage.txt): llama-cli refusing one-shot mode and spinning on closed stdin.
- [lab00/20-llama-cli-diagnostic.txt](../traces/lab00/20-llama-cli-diagnostic.txt), [lab00/21-llama-cli-diagnostic-2.txt](../traces/lab00/21-llama-cli-diagnostic-2.txt), [lab00/22-llama-cli-diagnostic-3.txt](../traces/lab00/22-llama-cli-diagnostic-3.txt): the three earlier hung baseline attempts, the third showing "No space left on device".
- [lab00/24-baseline-llama-completion.txt](../traces/lab00/24-baseline-llama-completion.txt): the working llama-completion one-shot run.
