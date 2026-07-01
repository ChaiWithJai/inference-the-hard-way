# Lab 00 — Prerequisites

## Objective

Inventory your hardware, pull every artifact the tutorial needs, and establish the baseline measurement you will compare everything against.

## Reading

* [IE] Preface, Ch. 0 (Inference), Ch. 1 (Prerequisites)
* [WP] §1 Executive Summary, §2 Efficiency as the Defining Constraint

## Steps

### 1. Inventory the machine

```sh
system_profiler SPHardwareDataType | grep -E "Chip|Memory"
sysctl hw.memsize
```

Record chip, unified memory, and — this matters most — the memory bandwidth of your chip from Apple's spec sheet (e.g., M1 Pro 200 GB/s, M4 Pro 273 GB/s). Write it down. Lab 07 turns this number into a speed prediction.

### 2. Clone the runtimes

```sh
mkdir -p ~/ithw && cd ~/ithw
git clone https://github.com/PrismML-Eng/llama.cpp
git clone https://github.com/PrismML-Eng/mlx
git clone https://github.com/PrismML-Eng/mlx-swift   # only if doing Lab 09
```

### 3. Pull the models

Pull Bonsai 8B in both formats (GGUF and MLX), plus Bonsai 1.7B for fast iteration, plus the FP16 or 4-bit Qwen3-8B baseline you will race against.

### 4. Build llama.cpp with Metal

```sh
cd ~/ithw/llama.cpp && cmake -B build -DGGML_METAL=ON && cmake --build build -j
```

### 5. Baseline run

```sh
./build/bin/llama-cli -m <bonsai-8b.gguf> -p "The memory wall is" -n 64
```

## Verify

Tokens stream. Record three numbers in a `measurements.md` file you will keep for the whole tutorial: model file size on disk, load time, rough tokens per second from the timing output.

## Say it out loud

"My machine has X GB/s of memory bandwidth. The Bonsai 8B file is 1.15 GB; the FP16 equivalent is 16.38 GB. Every generated token has to stream the whole weight file through that bandwidth. That single sentence is most of this tutorial."
