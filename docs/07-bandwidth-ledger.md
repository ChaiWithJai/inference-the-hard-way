# Lab 07 — The Bandwidth Ledger

## Objective

Do the ops:byte arithmetic yourself and use it to *predict* your Lab 04 measurements before explaining them. When your back-of-envelope predicts your benchmark, the mental model is real.

## Reading

* [IE] §2.4.1 Ops:Byte Ratio and Arithmetic Intensity, §2.4.2 LLM Inference Bottlenecks
* [IE] §3.1.2 Memory and Caches
* [WP] §2 "Memory Bandwidth Is the Real Bottleneck", Table 3, Table 4

## Steps

### 1. The decode ceiling

Decode speed at batch 1 is bounded by how fast weights stream:

```
max tok/s ≈ memory_bandwidth / bytes_per_forward_pass
```

Visualize what that division means on an M4 Pro (273 GB/s):

```
FP16  16.38 GB/token  ████████████████████████████████████████  ceiling ≈ 17 tok/s
Q1_0   1.15 GB/token  ███                                       ceiling ≈ 237 tok/s
                      └── bytes that must cross the bus per generated token ──┘
```

Compute both rows for your machine (bandwidth from Lab 00):

```
FP16:   16.38 GB / pass  →  BW / 16.38e9  = ____ tok/s
Q1_0:    1.15 GB / pass  →  BW / 1.15e9   = ____ tok/s
```

### 2. Compare to Lab 04

Put predicted next to measured. Measured will land below predicted (KV cache reads, activations, kernel overhead, imperfect bandwidth utilization) — compute the utilization percentage for each model. The FP16 baseline typically sits closer to its ceiling than the 1-bit model does. Why? The 1-bit kernel does more arithmetic per byte (inline unpack), pushing it toward the compute side. The whitepaper says exactly this about power in §4.4 — higher instantaneous draw, lower energy per token.

### 3. Explain prefill with the same ledger

At pp512, each byte of weights read is shared across 512 tokens of work — arithmetic intensity is ~512× higher, so the workload leaves the bandwidth-bound regime and the 14× byte saving stops mattering. Predict, therefore, near-parity prefill (WP Table 10 measured 1.0–1.13×). Check against your Lab 04 numbers.

### 4. The energy corollary

From [WP] Table 4: Bonsai draws *more* watts on MLX (31.9 vs 23.3) yet uses 5.6× less energy per token, because tokens finish faster than power rises. Recompute the mWh/token from watts and your tok/s using [WP] D.3's formula. Energy per token = power / (3.6 × rate).

### 5. Write the ledger

One page in `measurements.md`: bandwidth, both ceilings, both measured, utilizations, prefill parity, energy math. This page is the quantitative spine of the capstone write-up.

## Verify

Your predicted FP16 decode ceiling is within ~2× of measured, and the Bonsai:baseline ratio you predicted from pure byte-counting matches your measured speedup to first order.

## Going further

**Go deeper.** The whitepaper's section 2 states its thesis directly, that memory bandwidth is the real bottleneck. Set that claim next to your own utilization numbers, for example a Q4 model at 75 percent of its ceiling and a Q1 model at 39 percent. State whether your data supports the thesis, qualifies it, or does both. The honest answer is both. The ceiling number predicts the right order of magnitude, and the utilization gap shows what a single division cannot explain on its own.

Then recompute the energy cost per token using the formula from [WP] appendix D.3, with your own measured tokens per second. Applying that formula to the vendor's public model card gives an implied 27.8 watts for Bonsai against an implied 27.1 watts for the FP16 model on the same chip, a difference of about 5.2 times in energy per token. These are figures computed from the vendor's published numbers, not watts this lab measured directly. That gap comes from speed, not from a lower power draw, because tokens finish faster than power rises.

**Extension rep.** Price a machine you do not own, for example a laptop at around 68 gigabytes per second of memory bandwidth or a desktop GPU at around 1,008 gigabytes per second. Predict the model's decode ceiling on that machine. State which phase, prefill or decode, would change the most, and which would barely change.

Record the result and your self-rating in [SELF-ASSESSMENT.md](../SELF-ASSESSMENT.md).

## Say it out loud

"Batch-1 decode is a bandwidth problem: divide memory bandwidth by model bytes and you have a speed-of-light number. On my machine that predicts X tok/s for FP16 and Y for 1-bit, and I measured Z — the model streams the file every token. Prefill shares each byte across 512 tokens, so it is compute-bound and 1-bit barely helps, which both my numbers and Table 10 show. That asymmetry, one division, explains the whole whitepaper."
