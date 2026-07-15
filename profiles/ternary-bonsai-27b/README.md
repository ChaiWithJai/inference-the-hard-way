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

The published M4 Pro throughput uses llama.cpp and Metal. The completed local
trace uses LM Studio 0.4.19's MLX runtime, so it is useful local evidence but
not a direct reproduction of that table. See [`RESULTS.md`](RESULTS.md).

## Run the profile

Install the current MLX LM tool. This is the stock command shown on the model's
Hugging Face page:

```bash
uv tool install mlx-lm
```

The July 14, 2026 profile used stock `mlx-lm` 0.31.3 on an M4 Pro Mac. It
loaded the model and returned a completion. PrismML's written MLX guide still
mentions its fork, so record the version if a different install behaves
differently.

Start the MLX server in one terminal:

```bash
mlx_lm.server \
  --model prism-ml/Ternary-Bonsai-27B-mlx-2bit \
  --host 127.0.0.1 \
  --port 8080
```

Then run:

```bash
BONSAI_PROFILE_PYTHON="$HOME/.local/share/uv/tools/mlx-lm/bin/python" \
  ./profiles/ternary-bonsai-27b/run-profile.sh
```

The runner writes raw traces under
`profiles/ternary-bonsai-27b/traces/`. The summary belongs in
[`RESULTS.md`](RESULTS.md). Do not copy a number into the summary unless a
trace supports it.

### LM Studio path

LM Studio 0.4.19 indexed the same checkpoint from a directory of symlinks to
the existing Hugging Face cache, so no second 8.49 GB download was needed. It
identified the checkpoint as Qwen 3.5 architecture, 27B parameters, and 2-bit
MLX quantization.

With LM Studio's server on port 1234, first read the active model identifier
from `GET /v1/models`. The July 15 run returned `ternary-bonsai-27b-mlx`.
Reproduce the recorded runtime profile with:

```bash
BONSAI_BASE_URL=http://127.0.0.1:1234/v1 \
BONSAI_MODEL=ternary-bonsai-27b-mlx \
  ./profiles/ternary-bonsai-27b/run-profile.sh
```

On a 24 GB Mac, do not keep the stock MLX server and LM Studio's copy loaded at
the same time. Each runtime needs roughly the model footprint plus context and
working buffers.

## What the profile measures

* The model ID returned by the server.
* The machine chip, memory, and operating system.
* The downloaded artifact size.
* Time to first token for a short request.
* Output token rate after the first token.
* End-to-end prompt throughput for a long prompt, measured through time to first
  token and labeled separately from a pure runtime prompt-processing benchmark.
* Peak resident memory sampled from the server process during the full profile.
* Whether the model returns a valid OpenAI style tool call.
* Whether 16 and 256 output token limits leave room for a final answer after
  reasoning tokens.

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
