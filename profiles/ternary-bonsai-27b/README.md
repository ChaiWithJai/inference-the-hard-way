# Ternary Bonsai 27B profile

This profile applies the course's measurement method to
`prism-ml/Ternary-Bonsai-27B-mlx-2bit`. It keeps PrismML's published claims
separate from measurements made on this machine.

## What the model is

Ternary Bonsai 27B is PrismML's ternary version of Qwen3.6-27B. The language
weights use values from `{-1, 0, +1}` with one FP16 scale for each group of 128
weights. PrismML reports an information cost of about 1.71 bits per weight.
The current MLX format stores each ternary value in a 2-bit slot and stores a
scale and bias for each group, so the file on disk is larger than the ideal
5.9 GB representation.

The base architecture has 64 blocks. About three quarters use linear
attention and the remaining blocks use full attention. Only the full attention
blocks add to the normal KV cache as context grows. The model accepts text and
images and has a maximum context of 262,144 tokens.

## Source claims to verify

These are PrismML claims. They are not measurements from this repository.

| Claim | Published value | Primary source |
|---|---:|---|
| Ideal ternary language model size | about 5.9 GB | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |
| Deployed ternary GGUF size | about 7.2 GB | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |
| Current MLX bundle size | 8.49 GB | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |
| Thinking benchmark average | 80.49, or 94.6 percent of FP16 | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |
| M4 Pro decode rate, GGUF Metal | 18.0 tokens per second | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |
| M4 Pro prompt processing, GGUF Metal | 125 tokens per second | [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf) |

The published M4 Pro throughput uses llama.cpp and Metal. This profile uses the
MLX OpenAI compatible server, so the results are useful local measurements but
not a direct reproduction of that table.

## Run the profile

Start the MLX server in one terminal:

```bash
mlx_lm.server \
  --model prism-ml/Ternary-Bonsai-27B-mlx-2bit \
  --host 127.0.0.1 \
  --port 8080
```

Then run:

```bash
./profiles/ternary-bonsai-27b/run-profile.sh
```

The runner writes raw traces under
`profiles/ternary-bonsai-27b/traces/`. The summary belongs in
[`RESULTS.md`](RESULTS.md). Do not copy a number into the summary unless a
trace supports it.

## What the profile measures

* The model ID returned by the server.
* The machine chip, memory, and operating system.
* The downloaded artifact size.
* Time to first token for a short request.
* Output token rate after the first token.
* Prompt processing rate for a long prompt when the server reports it.
* Peak resident memory for the server process.
* Whether the model returns a valid OpenAI style tool call.

## Canonical sources

* [PrismML Bonsai 27B announcement](https://prismml.com/news/bonsai-27b)
* [PrismML Bonsai 27B documentation](https://docs.prismml.com/models/bonsai-27b)
* [PrismML formats and runtime support](https://docs.prismml.com/download/formats)
* [PrismML MLX guide](https://docs.prismml.com/run/mlx)
* [PrismML Bonsai 27B collection](https://huggingface.co/collections/prism-ml/bonsai-27b)
* [Ternary Bonsai 27B MLX model](https://huggingface.co/prism-ml/Ternary-Bonsai-27B-mlx-2bit)
* [PrismML demo repository](https://github.com/PrismML-Eng/Bonsai-demo)
* [Bonsai 27B whitepaper](https://github.com/PrismML-Eng/Bonsai-demo/blob/main/bonsai-27b-whitepaper.pdf)
* [Qwen3.6-27B base model](https://huggingface.co/Qwen/Qwen3.6-27B)

