# Lab 05 — Weights on Disk: Parsing Q1_0_g128 by Hand

## Objective

The crown-jewel lab. Open the GGUF file in raw bytes, find one weight tensor, unpack its sign bits and group scales with nothing but Python's `struct`, reconstruct real weights with the whitepaper's formula, and verify against the runtime. After this lab, "1-bit model" is not a phrase — it is a byte layout you have decoded personally.

## Reading

* [WP] §4.1 Deployable 1-bit Format (the formula: `w = s_g · (2b − 1)`, and `b_eff = 1.125` bits/weight)
* [IE] §4.2.2 Model File Formats, §5.1.1 Number Formats
* [GGUF spec](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)

## The layout you are about to decode

One group = 128 weights = 18 bytes on disk:

```
┌───────────────┬──────────────────────────────────────────────┐
│ scale (FP16)  │           128 packed sign bits               │
│    2 bytes    │                16 bytes                      │
└───────────────┴──────────────────────────────────────────────┘
        │                          │
        s_g              b ∈ {0,1} per weight
        └──────── w = s_g · (2b − 1) ────────▶  every weight is ±s_g

bits per weight = (2×8 + 128) / 128 = 1.125
```

## Steps

### 1. Read the GGUF header

```python
import struct

f = open("bonsai-8b-q1_0_g128.gguf", "rb")
magic = f.read(4)                                   # must be b'GGUF'
version, n_tensors, n_kv = struct.unpack("<IQQ", f.read(20))
print(magic, version, n_tensors, n_kv)
```

Write a small reader: magic (4 bytes, `GGUF`), version (u32), tensor count (u64), metadata KV count (u64). Then walk the metadata KVs and print them — architecture, context length, the quantization type enum. You should recognize whitepaper Table 1 line by line in this metadata.

### 2. Walk the tensor directory

Each tensor entry gives: name, n_dims, shape, dtype enum, byte offset. Print the first 20. Find a large one — e.g. a layer-0 MLP projection — and note its shape and offset.

### 3. Unpack one group

Per the format: each group of 128 weights is stored as one FP16 scale plus 128 packed sign bits (16 bytes). Seek to the tensor offset and read the first group:

```python
import numpy as np

f.seek(tensor_data_start + tensor_offset)
scale = np.frombuffer(f.read(2), dtype=np.float16)[0]
bits  = np.unpackbits(np.frombuffer(f.read(16), dtype=np.uint8))
w     = scale * (2.0 * bits - 1.0)          # WP §4.1, exactly
print(scale, w[:16])
```

(Confirm the exact block layout — scale-first vs bits-first, bit order — against the `Q1_0_g128` struct in the PrismML llama.cpp fork's `ggml` quant definitions. Reading that struct *is* part of the lab.)

### 4. Verify the arithmetic of the format

* Bits per weight: `(2×8 + 128) / 128 = 1.125`. ✔ matches [WP] §4.1.
* Predicted file size: `8.19e9 params × 1.125 / 8 bytes ≈ 1.15 GB`. ✔ matches your file on disk and Table 2.
* Every reconstructed weight is exactly `±scale` — two values per group, nothing else. That is what "1-bit" means physically.

### 5. Cross-check against the runtime

Dequantize the same tensor through the fork's own tooling (or MLX's dequantize) and compare a slice to your hand-unpacked values. Bit-exact or bust.

### 6. Bonus: the MLX packing

Redo step 3 mentally for MLX's scale+bias format: `s_mlx = 2s_g`, `b_mlx = −s_g`, giving 1.25 bits/weight ([WP] §4.1). Explain why the same model is 1.28 GB in MLX and 1.15 GB in GGUF. That 130 MB difference is a file-format story you can now tell precisely.

## Verify

Your hand-reconstructed weights match the runtime's dequantization exactly, and your predicted file size matches `ls -l` within container overhead.

## Say it out loud

"On disk, each weight is one sign bit; every 128 weights share one FP16 scale. Reconstruction is s·(2b−1), so effective storage is 1.125 bits per weight — a 14.2× reduction versus FP16, which is exactly the 16.38 GB → 1.15 GB in Table 2. I've parsed the bytes myself. And the point of the format is not disk savings: it is that 14× fewer bytes cross the memory bus on every decode step."
