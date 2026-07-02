# Lab 05 — how our AI ran it

We parsed the Bonsai-8B GGUF file byte by byte with a small Python script, reconstructed real weights from sign bits and a group scale, and cross-checked the result against the fork's own C dequantization code.

## What we did

We wrote a parser ([dogfood/bin/lab05_parse.py](../bin/lab05_parse.py)) that uses nothing beyond Python's standard library (`struct`, plus `sys`, `glob`, and `os` for plumbing) and numpy, in the spirit of what the lab asks. The header read cleanly: magic `b'GGUF'`, version 3, 399 tensors, 32 metadata pairs [trace](../traces/lab05/01-parse-gguf-by-hand.txt). The metadata came out self-consistent for this model: `general.architecture = qwen3`, 36 blocks, 65,536 context length, 32 attention heads with 8 KV heads [trace](../traces/lab05/01-parse-gguf-by-hand.txt). The whitepaper itself is not in the repo, so we could not check these values against its Table 1 directly.

Walking the tensor directory showed only two dtype enums in the whole file: 0 (F32, the norms) and 41, which the installed `gguf` package names Q1_0 [trace](../traces/lab05/02-crosscheck-runtime-dequant.txt); our own reader does not know that enum and printed it as `41(?)` [trace](../traces/lab05/01-parse-gguf-by-hand.txt). We picked `blk.0.ffn_down.weight` (shape 12288 by 4096) as the target and unpacked its first group. The FP16 scale was 0.02026367, and every reconstructed weight came out as exactly plus or minus that value, with `unique reconstructed values: [-0.02026367 0.02026367]` [trace](../traces/lab05/01-parse-gguf-by-hand.txt). The arithmetic checks passed: 1.125 bits per weight, and a predicted file size of 1.152 GB against 1.159 GB on disk [trace](../traces/lab05/01-parse-gguf-by-hand.txt).

Step 5, the runtime cross-check, did not go as written. The `gguf` Python package in our venv raised `NotImplementedError: Dequantization for Q1_0 is not yet implemented`, even though it could read the tensor and name its type [trace](../traces/lab05/02-crosscheck-runtime-dequant.txt). So we compiled a small C harness against the fork's built `libggml-cpu`, mirrored the `block_q1_0` struct, re-read the same 18 bytes at the same offset, and called the fork's `dequantize_row_q1_0` directly. The C reference reproduced our hand-unpacked 16 values bit exactly [trace](../traces/lab05/03-crosscheck-c-reference.txt).

## Footguns

- **numpy's default bit order is wrong for this format.** The lab's sample code uses `np.unpackbits`, which is MSB-first by default, but the fork's `dequantize_row_q1_0` reads bits LSB-first within each byte. With the default order, 64 of 128 positions in our test group came out with the wrong sign. The lab does tell you to confirm the layout against the fork's quant definitions, and that warning is load bearing. Use `bitorder='little'`. Evidence: [trace](../traces/lab05/01-parse-gguf-by-hand.txt).
- **The fork's own gguf-py cannot dequantize Q1_0.** The step 5 instruction "dequantize the same tensor through the fork's own tooling" fails in Python with `NotImplementedError` [trace](../traces/lab05/02-crosscheck-runtime-dequant.txt). The workaround is to cross-check in C against the fork's built `libggml-cpu`, which worked and matched bit exactly [trace](../traces/lab05/03-crosscheck-c-reference.txt).

## Traces

- [01-parse-gguf-by-hand.txt](../traces/lab05/01-parse-gguf-by-hand.txt): header, metadata, tensor directory, group unpack
- [02-crosscheck-runtime-dequant.txt](../traces/lab05/02-crosscheck-runtime-dequant.txt): gguf-py raises NotImplementedError for Q1_0
- [03-crosscheck-c-reference.txt](../traces/lab05/03-crosscheck-c-reference.txt): C harness matches hand unpack exactly
