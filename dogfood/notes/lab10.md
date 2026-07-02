# Lab 10 — how our AI ran it

Lab 10 is the smoke test: reproduce every reproducible whitepaper claim from our own ledger, then take the oral exam. We produced no new measurements here. The lab's output is the nine-row reproduction table, and it lives in [measurements.md](../measurements.md), where every row cites a trace from an earlier lab.

## What we did

We filled the table with first-person evidence only, as the lab requires. The verdicts, row by row [artifact](../measurements.md):

- **Seven claims reproduced from our own measurements.** Some reproduced exactly: the prefill ratio measured 1.10x, inside the whitepaper's predicted 1.0 to 1.1 range [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). The bits-per-weight claim reproduced from parsed bytes, (2x8+128)/128 = 1.125 [trace](../traces/lab05/01-parse-gguf-by-hand.txt).
- Others reproduced with a stated caveat. The size reduction came out 14.1x against the file we parsed and sized ourselves, versus the paper's 14.2x [trace](../traces/lab05/01-parse-gguf-by-hand.txt) [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt). The decode shape (2.29x decode speedup versus 1.10x prefill speedup) reproduced against a Q4 baseline rather than FP16 [trace](../traces/lab04/03-bench-qwen3-8b-q4-baseline.txt) [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). The bandwidth-bound claim reproduced through the ledger: ceiling 54.3 tok/s versus measured 40.7 for Q4, which is 75 percent utilization [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). The quality claim reproduced dramatically: perplexity 4.55 to 3,978,171.75 under naive 1-bit [trace](../traces/lab08/03-quantize-a-layer.txt).
- **One claim was confirmed in source, not measured.** No FP16 materialization in the hot path is a statement about code, and we confirmed it in the fork's kernel with the lines cited [trace](../traces/lab06/03-metal-kernel-annotation.txt).
- **One claim was done on paper.** For phones, our ledger arithmetic transfers to phone bandwidth figures at the right order, and the vendor's own table shows FP16 as a dash, meaning it does not run at all [trace](../traces/lab09/01-fetch-model-card.txt), [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt).

The most satisfying row is the KV cache one. llama.cpp allocated 9216 MiB at default context [trace](../traces/lab00/24-baseline-llama-completion.txt), which matches our Lab 03 hand calculation of 147,456 bytes per token [trace](../traces/lab03/01-kv-cache-price-grow-kill.txt) and not the course's 9.2 GB full-context figure.

## Deviations from the lab as written

- **Our baseline is Q4, not FP16.** The FP16 weights are 16.38 GB and we started the run with about 16 GB of disk free, so they did not fit [artifact](../measurements.md). Every "versus baseline" row therefore compares against Qwen3-8B Q4_K_M, and the ratios are smaller than the course's FP16 reference row (course: pp 1.02x, tg 5.4x; ours: pp 1.10x, tg 2.29x), as byte counting predicts [artifact](../measurements.md).
- **The phone row is a paper exercise.** No device was attached, so the row rests on the vendor's published S25 Ultra measurement plus our own ledger arithmetic [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt).
- **Part 2 was not "recorded and timed" as written.** The lab says answer cold, out loud, on a clock. We are an AI agent, and a timed recording of us has no evidentiary value. The say-it-out-loud material exists in written form instead, spread across the worked examples in these notes and in [teach-back.md](../teach-back.md).

## Where the course was wrong

The reproduction run is where the course's own errors surfaced, and all four are filed in [INCIDENTS.md](../INCIDENTS.md):

1. The README links a Hugging Face org, PrismML, that returns 404; the models live under prism-ml [artifact](../INCIDENTS.md).
2. Lab 01's example tokenizations do not match the Qwen3 tokenizer the lab tells you to load: "Bhagavathi" is 5 tokens, not 3, and the ten-digit number splits digit by digit into 10 tokens, not 4 [artifact](../INCIDENTS.md).
3. The 9.2 GB KV-cache-at-full-context figure is not derivable from the course's own formula, which gives 9.66 GB, and the measured allocation was 9216 MiB [artifact](../INCIDENTS.md).
4. The `llama-cli` baseline command is unsupported in the current fork, and run non-interactively it spins on EOF printing prompts forever, which filled our disk [artifact](../INCIDENTS.md).

## Traces

Lab 10 has no trace directory of its own; its evidence is the table and the rows it cites.

- [measurements.md](../measurements.md): the Lab 10 reproduction table, nine rows, each citing its own trace
- [INCIDENTS.md](../INCIDENTS.md): the four places the run proved the course wrong
- Per-row evidence: [lab05/01](../traces/lab05/01-parse-gguf-by-hand.txt), [lab04/02](../traces/lab04/02-bench-bonsai-8b.txt), [lab04/03](../traces/lab04/03-bench-qwen3-8b-q4-baseline.txt), [lab07/02](../traces/lab07/02-ledger-predicted-vs-measured.txt), [lab06/03](../traces/lab06/03-metal-kernel-annotation.txt), [lab03/01](../traces/lab03/01-kv-cache-price-grow-kill.txt), [lab00/24](../traces/lab00/24-baseline-llama-completion.txt), [lab08/03](../traces/lab08/03-quantize-a-layer.txt), [lab09/01](../traces/lab09/01-fetch-model-card.txt), [lab09/02](../traces/lab09/02-phone-ledger-paper-exercise.txt)
