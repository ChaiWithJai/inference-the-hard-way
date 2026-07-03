# Primer 04 — From Checkpoint to Running Model

## The model to load

Five stages sit between a checkpoint on Hugging Face and tokens on your screen: checkpoint, format, runtime, kernel, and silicon. At every stage, moving bytes costs more than multiplying them.

## The pipeline

```
CHECKPOINT ──▶ FORMAT ──▶ RUNTIME ──▶ KERNEL ──▶ SILICON
the weights    bytes on   loads and   the loop    the machine
themselves     disk       schedules   that reads  that moves
                          everything  the bytes   the bytes
```

Each stage makes one kind of decision, and each one has a lab that opens it up.

| Stage | What it decides | Example | Lab |
|---|---|---|---|
| Checkpoint | the weight values | Bonsai 8B | 02, 08 |
| Format | the byte layout on disk | GGUF `Q1_0_g128`, MLX 1-bit | 05 |
| Runtime | loading, batching, the KV cache, sampling | llama.cpp, MLX | 03, 04 |
| Kernel | the inner loop that reads bytes and multiplies | custom Metal and CUDA kernels | 06 |
| Silicon | how fast bytes can physically move | M-series, iPhone, NVIDIA | 07, 09 |

Two consequences of this pipeline come up again and again in the labs.

- **Stages multiply.** A new format needs a new kernel for every hardware target. That is why 1-bit Bonsai requires forks of llama.cpp and MLX rather than a configuration flag, and why "does it run on X" is a kernel question.
- **One checkpoint can ship in several formats.** Bonsai ships as GGUF at 1.15 GB and as MLX at 1.28 GB. The values are the same and the byte layout differs. Lab 05 has you explain the 130 MB difference from the bytes themselves.

## The memory hierarchy

The silicon stage needs one more idea. Data sits in a hierarchy, and each level closer to the compute units is roughly ten times faster and holds far less.

```
disk ──▶ RAM ──▶ on-chip cache ──▶ registers ──▶ compute units
slow, large                                      fast, small
```

The compute units are almost never the limit. A modern chip can multiply numbers much faster than memory can deliver them. The main cost in inference is streaming the weights from RAM to the chip over the memory bus. The bus has a fixed capacity, quoted in GB/s on the spec sheet, and during decode it must carry the entire weight file for every generated token.

This is why the one division in the orientation, bandwidth divided by model size, predicts real decode speeds. It is also why the kernel's job in Lab 06 is to keep the bus busy, not to do clever math.

## Sorting problems by stage

Once you hold the pipeline, you can sort an inference problem by stage before you debug it.

| Symptom | Stage to check |
|---|---|
| Wrong or degraded outputs | checkpoint |
| File size or compatibility problems | format |
| A missing feature, e.g., no batching | runtime |
| Runs on CUDA but not on Metal | kernel |
| A speed ceiling that no software change moves | silicon |

A large part of inference debugging is checking the right stage first. By Lab 09, which runs the same model on a phone, you will do this sorting quickly.

## Unload these misconceptions

- **The GPU is the bottleneck.** During decode, the memory bus is the bottleneck. The compute units wait while the weights stream in, and a faster GPU with the same bandwidth decodes no faster at batch size 1.
- **Inference speed is about FLOPs.** FLOPs set the speed of prefill only. Decode, where users spend most of their waiting time, is set by bytes moved per token.
- **A model format is a packaging detail.** The format decides the exact byte layout the kernel must read, so the format affects speed. A new format needs a new kernel on each hardware target.
- **Runtimes are interchangeable wrappers.** The runtime handles the KV cache, batching, and sampling. Two runtimes can behave very differently on the same model and the same hardware.

## Check the model loaded

1. Name the five stages, in order.
   *Checkpoint, format, runtime, kernel, silicon.*
2. Why does a new format require new engineering for each hardware target?
   *Each format needs a kernel that can read its byte layout on each kind of silicon.*
3. What is the expensive operation in inference, physically?
   *Moving bytes from RAM to the chip over the memory bus.*
4. Your decode speed stays capped no matter what software you change. Which stage is the limit?
   *Silicon. You have reached the memory bandwidth ceiling, so the fix is fewer bytes per token or a wider bus.*
