# Lab 10 — Smoke Test: Reproduce the Whitepaper

## Objective

KTHW's smoke test proves the cluster serves traffic. Ours proves the understanding serves questions. Reproduce every reproducible claim in the whitepaper from your own `measurements.md`, and take the oral exam.

## Reading

* [WP] end to end, second full read. It will be a different paper than it was two weeks ago.

## Part 1 — The reproduction table

Fill this from your own labs. Every row must cite your own measurement or calculation, not the paper's.

| Whitepaper claim | Source | Your evidence | Lab |
|---|---|---|---|
| 1.125 bits/weight effective | §4.1 | parsed bytes: (2×8+128)/128 | 05 |
| 14.2× size reduction (16.38 → 1.15 GB) | Table 2 | `ls -l` + param math | 05 |
| Decode speedup ≫ prefill speedup | Tables 3, 10 | your llama-bench rows | 04 |
| Decode is bandwidth-bound | §2, App. A | ledger prediction vs measured | 07 |
| Prefill ~1.0–1.1× under 1-bit | Table 10 | your pp512 ratio | 04 |
| No FP16 materialization in the hot path | App. A | annotated kernel lines | 06 |
| KV cache scale (144 KB/tok; GB at long context) | Table 1 math | hand calc + logged growth | 03 |
| Naive 1-bit destroys quality (the moat exists) | §2, §3 | your Lab 08 perplexity delta | 08 |
| Phone: fit is the feature, not speed | Table 3 fn. | phone run or ledger exercise | 09 |

## Part 2 — The oral exam

Answer cold, out loud, timed. These are calibrated to real technical screens: interviewers at inference companies ask variants of the first three constantly.

1. Why is token generation memory-bandwidth-bound and prefill compute-bound? (60s)
2. What is the KV cache, what does it cost per token on this model, and why did they choose GQA? (60s)
3. What exactly does the Q1_0_g128 kernel do differently from a Q4_0 kernel? (60s)
4. Bonsai draws *more* power than FP16 on MLX yet uses 5.6× less energy per token — reconcile. (45s)
5. Why did 1-bit historically fail, and what does Bonsai's benchmark table imply about their method — without knowing the method? (90s)
6. A hospital CTO asks: "Is a 1-bit model accurate enough for clinical use?" Answer honestly, using Table 5 and your Lab 08. (90s)
7. A skeptical researcher says "1-bit quantization must wreck reasoning." Respond using your own reproduction, not the vendor's claims. (90s)

Record yourself. Anything you reach for notes on → reopen that lab.

## Verify

Every table row is filled with first-person evidence, and all seven answers run without notes inside their time boxes.

## Say it out loud

The exam *is* the say-it-out-loud. Question 7 is the whole job in one prompt.
