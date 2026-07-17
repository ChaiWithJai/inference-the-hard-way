# Inference The Hard Way

This tutorial walks you through 1-bit LLM inference the hard way. This guide is not for someone looking for `pip install` and a chat window. Inference The Hard Way is optimized for learning, which means taking the long route to ensure you understand each layer required to move a language model from bytes on disk to tokens on screen.

> The results of this tutorial are not production ready. They are something better: they are yours. You will have touched every layer with your own hands.

The structure is a deliberate homage to [kubernetes-the-hard-way](https://github.com/kelseyhightower/kubernetes-the-hard-way). Where Kelsey bootstraps a cluster component by component, we bootstrap understanding of an inference deployment layer by layer: tokenizer, forward pass, KV cache, weight format, kernel, bandwidth, energy.

**Prefer to read in a browser?** The same labs are available as an interactive reader with progress tracking and animated diagrams: open [`index.html`](index.html) locally (`python3 -m http.server`, then visit `localhost:8000`) or use the hosted version linked in the repo description.

## The one idea

Read [docs/orientation.md](docs/orientation.md) once before Lab 00. It gives you the single sentence the whole tutorial hangs off of — *every generated token streams the entire weight file through the memory bus* — and the map of how each lab feeds it.

## The Primer (optional)

An optional five-part primer sits between the orientation and Lab 00. The labs ask you to work with an unfamiliar architecture, an unfamiliar file format, and unfamiliar hardware limits while you type commands. The primer covers that background ahead of time: where a model comes from, what a transformer is, the stages between a checkpoint and a running model, and why the tutorial is designed this way. Each primer has no commands and takes five to eight minutes to read. [Primer 00](docs/primer/00-using-this-primer.md) opens with a three-question self-test, and if you pass it you should skip straight to Lab 00.

## Target Audience

The target audience is an experienced application engineer who ships AI products but has been told, correctly, that their knowledge of the layer below the API is superficial. You know what a model does. This tutorial is about what a model *is* at inference time: which bytes move, where they sit, and why the memory bus, not the ALU, sets the speed limit.

## Why Bonsai

Every lab runs against a real deployed artifact: the PrismML 1-bit Bonsai family. Bonsai is a useful teaching subject because it is extreme. At 1 bit per weight, every layer of the stack is forced into the open: the storage format cannot hide behind FP16 convention, the kernels must be custom, and the bandwidth math is dramatic enough to measure on a laptop.

## How to use this tutorial

1. Read [docs/orientation.md](docs/orientation.md) once. It gives you the single idea that makes the rest make sense. If the layer below the API is new to you, read the optional [primer](docs/primer/00-using-this-primer.md) next.
2. Do the assigned reading *before* each lab, not after. The lab is where the reading becomes yours.
3. Work through the labs in order, from 00 to 12. Run the commands as you read them and keep every measurement in one `measurements.md` file — it becomes the spine of the capstone.
4. Do not skip a lab's two gates. **Verify** is a command whose output proves the lab worked. **Say it out loud** is one paragraph you can speak without notes — because the job this tutorial prepares you for is standing between a skeptical ML researcher and a non-technical executive, and holding both conversations.

A worked learning plan and self-assessment ledger are in `LEARNING-PLAN.md` and `SELF-ASSESSMENT.md`.

The labs build on each other. Do them in order the first time.

## The three parts

- **The moving parts (Labs 00–04).** What actually happens at inference time: tokens, the forward pass, the KV cache, and the two phases — prefill and decode — that obey different physics.
- **The bytes (Labs 05–08).** Open the weight file in raw bytes, read the kernel that consumes them, do the bandwidth arithmetic, and quantize a layer yourself to learn what 1-bit destroys.
- **Prove it (Labs 09–12).** Take the same model across a device boundary, reproduce every reproducible claim in the whitepaper, ship a glass-box demo, and teach it back.

## Reading Track

Each lab assigns pre-reading. Two texts carry the tutorial:

* **[IE]** Kiely, *Inference Engineering* (Baseten Books, 2026) — the vocabulary and the why.
* **[WP]** PrismML, *1-bit Bonsai 8B* whitepaper (March 2026) — the system under study.

Read the assigned sections before the lab, not after. The lab is where the reading becomes yours.

## Component Versions

* [1-bit Bonsai](https://huggingface.co/PrismML) 8B / 4B / 1.7B — GGUF `Q1_0_g128` and MLX 1-bit `g128`
* [PrismML-Eng/llama.cpp](https://github.com/PrismML-Eng/llama.cpp) — CUDA + Metal kernels for Q1_0_g128
* [PrismML-Eng/mlx](https://github.com/PrismML-Eng/mlx) — MLX fork with 1-bit support (macOS)
* [PrismML-Eng/mlx-swift](https://github.com/PrismML-Eng/mlx-swift) — iOS/iPadOS runtime
* Python 3.11+, PyTorch (CPU is fine), NumPy

## Hardware

One Apple silicon Mac is required. Everything else is optional.

* **Required:** Apple silicon Mac (M1 or later). All core labs run here.
* **Optional:** NVIDIA GPU for the CUDA variants of Labs 06–07.
* **Conditional:** iPhone/iPad for Lab 09. The whitepaper's numbers come from an iPhone 17 Pro Max (12 GB); older devices should use Bonsai 1.7B (274 MB) or treat the lab as a reading exercise against Appendix D.

You also need comfort with a terminal, basic Python, and about a weekend of focused time.

## Labs

* [Orientation — The One Idea](docs/orientation.md)
* [Primer 00 — Using This Primer](docs/primer/00-using-this-primer.md) *(optional)*
* [Primer 01 — Why the Tutorial Is Shaped This Way](docs/primer/01-why-this-shape.md) *(optional)*
* [Primer 02 — Where a Model Comes From](docs/primer/02-where-models-come-from.md) *(optional)*
* [Primer 03 — The Anatomy of a Transformer](docs/primer/03-anatomy-of-a-transformer.md) *(optional)*
* [Primer 04 — From Checkpoint to Running Model](docs/primer/04-from-checkpoint-to-running-model.md) *(optional)*
* [Lab 00 — Prerequisites](docs/00-prerequisites.md)
* [Lab 01 — The Tokenizer](docs/01-tokenizer.md)
* [Lab 02 — The Forward Pass](docs/02-forward-pass.md)
* [Lab 03 — The KV Cache](docs/03-kv-cache.md)
* [Lab 04 — Prefill versus Decode](docs/04-prefill-vs-decode.md)
* [Lab 05 — Weights on Disk: Parsing Q1_0_g128 by Hand](docs/05-weights-on-disk.md)
* [Lab 06 — Reading the Kernel](docs/06-reading-the-kernel.md)
* [Lab 07 — The Bandwidth Ledger](docs/07-bandwidth-ledger.md)
* [Lab 08 — Quantize a Layer Yourself](docs/08-quantize-a-layer.md)
* [Lab 09 — Cross-Device: Phone-Class Inference](docs/09-cross-device.md)
* [Lab 10 — Smoke Test: Reproduce the Whitepaper](docs/10-smoke-test.md)
* [Lab 11 — Capstone: Glass-Box Inference](docs/11-capstone-glass-box.md)
* [Lab 12 — Cleanup: Teach It Back](docs/12-cleanup-teach-back.md)

## Model profiles

The labs teach one inference system in depth. The profiles apply the same
evidence rules to newer models without rewriting the course around each
release.

* [Ternary Bonsai 27B on an M4 Pro](profiles/ternary-bonsai-27b/README.md)

## The Capstone

Lab 11 produces the artifact this whole tutorial exists to create: a demo that exposes the internals of inference as it happens — prefill, decode, KV cache growth, bandwidth consumption — rendered live. The industry hides this surface; this tutorial argues it is the most valuable real estate in an inference product's UI. The capstone plus the Lab 10 write-up is a complete, sendable proof of depth.

## A Note on Scope

This tutorial covers inference only. There is no training, no fine-tuning, no RLHF. That is not a gap; it is the point. The economics of deployed AI are set at inference time, and the model under study exists precisely because someone optimized a model that was already trained.

## License and attribution

The written lessons are licensed under Creative Commons Attribution 4.0 (CC-BY-4.0). Any code is licensed under the Apache License 2.0. The structure is an homage to Kelsey Hightower's Kubernetes The Hard Way. See [ATTRIBUTION.md](ATTRIBUTION.md) for details.
