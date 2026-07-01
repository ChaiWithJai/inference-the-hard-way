# Lab 08 — Quantize a Layer Yourself

## Objective

Implement group-wise 1-bit quantization from scratch in NumPy, apply it to one real layer, and measure what it destroys. This lab is where you earn the right to say "naive 1-bit fails" — and to explain, precisely, what PrismML's method must be doing better.

## Reading

* [IE] §5.1 Quantization (all: number formats, approaches, measuring quality impact)
* [WP] §2 "Why 1-Bit Has Remained Out of Reach", §3 What Makes PrismML Different

## Steps

### 1. The naive quantizer

```python
import numpy as np

def quantize_1bit_g128(W, g=128):
    flat = W.reshape(-1, g)                      # groups of 128
    scale = np.abs(flat).mean(axis=1, keepdims=True)   # one choice of s_g
    bits  = (flat >= 0).astype(np.float32)
    W_hat = scale * (2*bits - 1)
    return W_hat.reshape(W.shape), scale, bits
```

Note your scale choice (mean absolute value) is *a* choice. Try max-abs and RMS variants too.

### 2. Hurt a real layer

Pull one linear layer's FP16 weights from the Qwen3 baseline (or any small model). Quantize it. Measure per-group reconstruction error (MSE, and cosine similarity between W and Ŵ rows).

### 3. Hurt a real model

Take a small model you can run end-to-end (Qwen3-0.6B is ideal), replace *all* linear layers with your naive 1-bit reconstruction, and evaluate: perplexity on a text file, or even just generate 100 tokens and read them. Watch quality collapse — this is [WP] §2's "failure mode is often qualitative" made visceral.

### 4. Name the gap

Write one paragraph: naive sign+scale quantization of a trained FP16 model loses X; Bonsai 8B scores 70.5 average, within ~9 points of its FP16 parent. Whatever closes that gap — the compression method the whitepaper describes only at a high level, an incremental adaptation far cheaper than training from scratch — is precisely the company's moat. You cannot see inside it, but you can now state its boundary conditions exactly.

### 5. Bonus: pack it

Bit-pack your `bits` array with `np.packbits` and write scale+bits to a binary file in Lab 05's layout. Read it back with your Lab 05 parser. You have now written and read the format end to end.

## Verify

Your quantized small model runs and is measurably, obviously worse than its parent — and your write-up states the delta numerically.

## Say it out loud

"I implemented group-wise 1-bit quantization myself: sign bit per weight, one FP16 scale per 128. Applied naively post-hoc, it wrecks the model — which is the historical reason 1-bit stayed out of reach. Bonsai lands within ten points of its FP16 parent at 1/14th the size, so the interesting IP is not the storage format, which I can write in ten lines — it is the method that preserves capability under it. That is what the math moat actually protects."
