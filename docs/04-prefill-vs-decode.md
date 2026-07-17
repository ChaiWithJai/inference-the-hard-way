# Lab 04 — Prefill versus Decode

## Objective

Measure the two phases of inference on your own machine and reproduce the shape of whitepaper Table 3: prompt processing barely improves under 1-bit; token generation improves 5–8×. This asymmetry is the single most interview-ready fact in the tutorial.

## Reading

* [IE] §2.4 Calculating Inference Bottlenecks (ops:byte ratio, arithmetic intensity)
* [WP] §4.3 Cross-platform Throughput, Appendix A ("Why 1-bit models are faster"), Appendix D.1

## The idea

Prefill processes all prompt tokens in parallel: lots of math per byte of weights read → **compute-bound**. Decode produces one token at a time: the entire weight file streams through memory to produce a single token → **bandwidth-bound**. Shrinking weights 14× therefore transforms decode and barely touches prefill.

```
PREFILL   weights read ONCE ──▶ [tok][tok][tok] ... [tok]   512 tokens share the read
          █████████████████████ ALUs saturated              → compute-bound

DECODE    weights read ──▶ [tok]                             1 token per full read
          weights read ──▶ [tok]                             bus saturated, ALUs idle
          weights read ──▶ [tok]                             → bandwidth-bound
```

## Steps

### 1. Benchmark Bonsai

```sh
./build/bin/llama-bench -m <bonsai-8b.gguf> -p 512 -n 128
```

Record pp512 and tg128.

### 2. Benchmark the baseline

Run the same command against your Qwen3-8B baseline (FP16 if it fits in memory, Q4 otherwise — record which).

### 3. Build your own Table 3 row

| Model | pp512 (tok/s) | tg128 (tok/s) |
|---|---|---|
| Bonsai 8B Q1_0_g128 | | |
| Qwen3-8B baseline | | |
| **Speedup** | | |

Whitepaper reference for M4 Pro / Metal: pp 498 vs 490 (1.02×), tg 85 vs 16 (5.4×). Your absolute numbers will differ by chip; the *shape* — decode speedup an order of magnitude larger than prefill speedup — must reproduce.

### 4. Feel it

Run `llama-cli` interactively with a long pasted prompt. Notice the pause before the first token (prefill) and the steady stream after (decode). Time-to-first-token and inter-token latency are different physical regimes; you just watched both.

## Verify

Your decode speedup is several times your prefill speedup. If it is not, check that Metal is actually enabled and the baseline isn't swapping.

## Going further

**Go deeper.** The whitepaper's Appendix A argues that 1-bit models are faster, and its Table 3 shows the shape of that argument. Restate the argument in your own numbers. Say how your decode number moved from your baseline to your 1-bit result, and say that it moved because the model's bytes fell by your own measured ratio. Then say how much your prefill number moved, and say that it moved by much less because each byte was already shared across many tokens during that phase. If you cannot compare against an FP16 baseline because it did not fit on your machine, use the byte ratio you can compute against whatever baseline you do have, and say so plainly. This lab's own baseline was a 4-bit model, not FP16, for that same reason, and the measured decode speedup was 2.29 times that baseline. The vendor's whitepaper reports a figure of 5 to 8 times faster, but that figure compares against the vendor's own FP16 baseline, not a 4-bit one.

**Extension rep.** Before you benchmark a smaller model, predict its decode speed from its file size. Write your predicted number down. Then run the benchmark and compare your prediction against the measured number.

Record the result and your self-rating in [SELF-ASSESSMENT.md](../SELF-ASSESSMENT.md).

## Say it out loud

"Prefill is compute-bound because prompt tokens batch; decode is bandwidth-bound because every token re-reads all weights. Bonsai cuts bytes-moved about 14×, so on my machine decode sped up X× while prefill moved only Y×. Same model, same math — different bottleneck per phase. Any inference optimization pitch that doesn't say which phase it targets is incomplete."
