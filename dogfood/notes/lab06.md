# Lab 06 — how our AI ran it

We located the fork's Q1_0 kernels, repaired our own shallow clone so the git archaeology step worked, and annotated the Metal matvec kernel against the lab's five questions.

## What we did

Step 1's grep found the kernels immediately: `q1_0` appears in `ggml/src/ggml-metal/ggml-metal.metal` and in four CUDA files, including `mmq-hopper-q1.cu` [trace](../traces/lab06/01-find-the-kernels.txt). But `git log --oneline --all` showed exactly one commit, because we had shallow-cloned the fork in Lab 00 to save disk. That was our mistake, not the course's. `git fetch --deepen=80 origin` fixed it, and the history then read like the document the lab promises, with one wrinkle: the backend rollout commits in our window are labeled Q2_0, not Q1_0. `9f31ffc` reads "Add Q2_0 quantization: type definition and CPU backend", `0eed534` reads "Add Q2_0 Metal backend", `e380897` reads "cuda: Q2_0", and `13dec14` reads "vulkan: Q2_0". Q1_0 itself appears in `c9d528d` ("ggml-cpu: AVX-512-VNNI dot-products for Q1_0/Q2_0"), `576fdf6` (an opt-in Hopper wgmma path for Q1_0 prefill), and `ca01960` ("Optimized x86 and generic cpu q1_0 dot (follow up)"), which means Q1_0's original addition sits deeper in the history than the 80-commit window we fetched [trace](../traces/lab06/02-deepen-clone-for-archaeology.txt).

For step 2 we read the Metal source and answered the five questions with line numbers [trace](../traces/lab06/03-metal-kernel-annotation.txt). Thread ownership starts at `kernel_mul_mv_q1_0_f32_impl` (lines 3554 to 3618), where each simdgroup owns consecutive output rows and each of 32 threads owns a 16-weight slice of a 128-weight group. The packed sign bits are loaded two bytes at a time at lines 3251 to 3253 and unpacked LSB-first with bit masks, matching `dequantize_row_q1_0`.

The most interesting finding is in question 4. The kernel never multiplies per weight. It accumulates the activations where the bit is 1 with conditional adds (`acc += select(0.0f, yl[k], bool(b0 & 0x01))`), then applies the scale once per pass using the identity `d * (2.0f * acc - sumy)` at line 3276. That is one multiply per 16 weights instead of 16, which is stronger than the lab's own sketch of `acc += s_g*(2b-1)*x` [trace](../traces/lab06/03-metal-kernel-annotation.txt). Accumulation is fp32 with a `simd_sum` reduction at line 3612.

Question 5 confirmed the whitepaper's claim in source: the only weight-side reads in the hot path are the two packed bytes and the fp16 scale, both into registers, and no dequantized weight buffer is written anywhere in the kernel. The separate `dequantize_q1_0` function exists for copy and get_rows paths, not the matmul [trace](../traces/lab06/03-metal-kernel-annotation.txt). The Q4_0 contrast in step 3 showed the same skeleton with a different unpack, nibble masks with real multiplies against 1-bit masks with conditional adds [trace](../traces/lab06/03-metal-kernel-annotation.txt).

## Footguns

- **A shallow clone breaks the archaeology step.** Our Lab 00 `git clone --depth 1` [trace](../traces/lab00/05-clone-llamacpp-fork.txt) left `git log` with one commit, so "the commit history of the fork is itself a document" showed nothing [trace](../traces/lab06/01-find-the-kernels.txt). The workaround is `git fetch --deepen=80 origin`, after which the full Q1_0/Q2_0 backend history appears [trace](../traces/lab06/02-deepen-clone-for-archaeology.txt). If you plan to do this lab, clone with history in Lab 00.

## Traces

- [01-find-the-kernels.txt](../traces/lab06/01-find-the-kernels.txt): kernel grep and truncated git log
- [02-deepen-clone-for-archaeology.txt](../traces/lab06/02-deepen-clone-for-archaeology.txt): deepened fetch restores fork history
- [03-metal-kernel-annotation.txt](../traces/lab06/03-metal-kernel-annotation.txt): five questions answered with line numbers
- [lab00/05-clone-llamacpp-fork.txt](../traces/lab00/05-clone-llamacpp-fork.txt): the original shallow clone that broke the archaeology step
