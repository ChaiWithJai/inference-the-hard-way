# Orientation — The One Idea

Read this once, before Lab 00. It is the only page in the tutorial with no commands.

## The sentence

> **Every generated token streams the entire weight file through the memory bus.**

That is the whole tutorial. An 8B-parameter model in FP16 is 16.38 GB on disk. To produce *one* token of output, essentially all of those bytes must travel from memory to the compute units. Then again for the next token. And again. The arithmetic units spend most of their time waiting; the memory bus sets the speed limit. This is called being **bandwidth-bound**, and it is the defining constraint of LLM inference at batch size 1.

Once you hold that sentence, everything else follows:

```
max tokens/sec  ≈  memory bandwidth (GB/s)  ÷  model size (GB)
```

One division. It predicts your laptop's decode speed, your phone's decode speed, and why a 1-bit model — 14× fewer bytes — decodes roughly an order of magnitude faster while producing the same architecture's output.

## The map

Each lab hands you one component of that sentence:

```mermaid
flowchart TD
    A["Lab 01 — Tokenizer<br/><i>what a token is</i>"] --> B["Lab 02 — Forward Pass<br/><i>what one token costs</i>"]
    B --> C["Lab 03 — KV Cache<br/><i>what generation remembers</i>"]
    C --> D["Lab 04 — Prefill vs Decode<br/><i>the two physical regimes</i>"]
    D --> E["Lab 05 — Weights on Disk<br/><i>the bytes themselves</i>"]
    E --> F["Lab 06 — The Kernel<br/><i>who reads the bytes</i>"]
    F --> G["Lab 07 — Bandwidth Ledger<br/><i>the one division, verified</i>"]
    G --> H["Lab 08 — Quantize Yourself<br/><i>what 1-bit destroys</i>"]
    H --> I["Lab 09 — Cross-Device<br/><i>same physics, smaller pipe</i>"]
    I --> J["Lab 10 — Smoke Test<br/><i>reproduce the whitepaper</i>"]
    J --> K["Lab 11 — Capstone<br/><i>render the internals live</i>"]
    K --> L["Lab 12 — Teach It Back<br/><i>prove you own it</i>"]
```

The order matters. You cannot price the KV cache (Lab 03) before you have seen the attention heads it caches (Lab 02). You cannot verify the bandwidth ledger (Lab 07) before you have benchmark numbers (Lab 04) and a byte count you trust because you parsed it yourself (Lab 05).

## The two phases, up front

Inference has two phases that obey different physics. You will measure this in Lab 04 and explain it in Lab 07, but hold the shape from the start:

| | Prefill (reading your prompt) | Decode (writing the answer) |
|---|---|---|
| Tokens processed | all at once, in parallel | one at a time |
| Weights read | once, shared across all prompt tokens | once *per token* |
| Bottleneck | compute (the ALUs) | memory bandwidth (the bus) |
| What 1-bit does | almost nothing (~1.0–1.1×) | transforms it (5–8×) |

A 14× reduction in bytes helps only the phase that is limited by bytes. That asymmetry is the most useful single fact in the tutorial.

## How each lab is built

Every lab has the same skeleton, and each section has a job:

- **Objective** — what you will be able to do afterward, not just what you will read.
- **Reading** — assigned *before* the lab. The lab is where the reading becomes yours.
- **Steps** — commands you type and code you run. Nothing is simulated.
- **Verify** — a command whose output proves the lab worked. Do not continue past a failed verify.
- **Say it out loud** — one paragraph you can speak without notes. If you reach for the page, reopen the lab. This is the retention mechanism, not a formality: you are training to explain the layer below the API to both a skeptical researcher and a non-technical decision-maker.

Keep one `measurements.md` file for the whole tutorial. Every number you record feeds Lab 10's reproduction table and Lab 11's capstone.

Now go run Lab 00.
