# Lab 06 — Reading the Kernel

## Objective

Answer the question every skeptical engineer asks — "so what is the kernel actually doing?" — by reading PrismML's own Metal shader (and optionally the CUDA kernel) for Q1_0_g128 and annotating it line by line. You are not writing a kernel. You are learning to read one, which is an underrated superpower: it lets you hold a real conversation with the people who do write them.

## Reading

* [IE] §4.1 CUDA, §4.1.1–4.1.3 (kernels for inference, kernel selection, kernel fusion)
* [WP] Appendix A (Implementation across backends) — this lab is Appendix A with the code open

## The shape you are looking for

Every quantized matvec kernel has the same skeleton; only the unpack differs:

```
for each output row this thread owns:
    for each group of 128 weights:
        load s_g            (one FP16 scale, 2 bytes)      ┐
        load sign bits      (16 packed bytes)              │ registers only —
        unpack              (shifts and masks, inline)     │ no FP16 weight tensor
        acc += s_g·(2b−1) · x[...]                         ┘ is ever materialized
    write acc to output
```

Your job in this lab is to find each of those lines in the real Metal source and prove the claim in the right-hand column.

## Steps

### 1. Find the kernels

```sh
cd ~/ithw/llama.cpp
git log --oneline --all | head -30          # find the Q1_0 commits
grep -rn "q1_0" ggml/src --include="*.metal" -l
grep -rn "q1_0" ggml/src --include="*.cu" -l
```

The commit history of the fork is itself a document: it shows what upstream llama.cpp lacked and exactly what PrismML added. Git archaeology — reading a fork's diff against its upstream — is the fastest honest way to see what a company's engineering actually consists of.

### 2. Read the dequant path

Open the Metal matrix-vector kernel for Q1_0_g128 and annotate, in comments or a notebook, the answers to five questions:

1. Where does one thread's work start — which rows/groups does it own?
2. Where is the FP16 group scale loaded?
3. Where are the packed sign bits loaded, and what instruction unpacks them (shifts/masks)?
4. Where does the multiply-accumulate happen, and in what precision?
5. Confirm the whitepaper's claim: at no point is a full FP16 weight tensor materialized in memory — the unpack happens inline, inside the matmul. Point to the lines that prove it.

### 3. Contrast with a standard kernel

Open the Q4_0 or Q8_0 kernel next to it. The structure is the same; the unpack differs. Now you can articulate what "custom kernel work" actually meant for this team: a new unpack path inside an existing kernel skeleton, per backend, per shader language.

### 4. Map the surface area

List the backends the fork had to touch (CUDA, Metal via llama.cpp, MLX, mlx-swift) and note that each is an independent implementation — [WP] Appendix A says so, and now you have seen why: different kernel abstractions, different shader languages.

## Verify

You can walk another engineer through the Metal kernel's dequant-inside-matmul in under five minutes with the code on screen, answering all five questions.

## Say it out loud

"A kernel is the GPU function that actually executes an operator — here, matrix multiply. Bonsai's kernel loads packed sign bits and a group scale, unpacks with shifts and masks inline, and accumulates — it never expands to FP16 in memory, which is the whole point: the bandwidth saving survives into execution. Supporting one new format meant reimplementing that unpack in CUDA, Metal, MLX, and mlx-swift separately, because each runtime exposes a different kernel model."
