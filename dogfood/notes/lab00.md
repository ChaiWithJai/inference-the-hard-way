# Lab 00 — how our AI ran it

The lab asks for a hardware inventory, the runtime clones, the model pulls, a Metal build of llama.cpp, and a baseline generation run. Everything completed, including the baseline, but the lab's own baseline command does not work in the current fork and we hit several setup problems on the way.

## What we did

We inventoried the machine first: a MacBook Pro with an Apple M4 Pro chip, 24 GB of unified memory (25,769,803,776 bytes), and about 16 GB of free disk [trace](../traces/lab00/01-hardware-inventory.txt). We recorded 273 GB/s as the memory bandwidth in measurements.md, the M4 Pro figure the lab itself cites from Apple's spec sheet. The tooling check showed the gaps: `cmake: command not found`, system Python 3.14.5, and no torch, transformers, or numpy [trace](../traces/lab00/02-tooling-inventory.txt). We installed cmake 4.3.4 with Homebrew [trace](../traces/lab00/04-brew-install-cmake.txt) and, because Homebrew also had Python 3.13 available [trace](../traces/lab00/03-python-and-brew-options.txt), created the venv with `/opt/homebrew/bin/python3.13` [trace](../traces/lab00/09-venv-create.txt) and installed torch, numpy, transformers, huggingface_hub, mlx, and mlx-lm into it [trace](../traces/lab00/10-venv-pip-install.txt).

We cloned the two forks with `git clone --depth 1` to save time [trace](../traces/lab00/05-clone-llamacpp-fork.txt) [trace](../traces/lab00/08-clone-mlx-fork.txt). That was our own mistake. It looked harmless in Lab 00 and broke Lab 06, where the commit history of the fork is the study object and a shallow clone has one commit. We had to deepen the clone there with `git fetch --deepen=80` [trace](../traces/lab06/02-deepen-clone-for-archaeology.txt). If you plan to do Lab 06, clone with history now.

The README's Hugging Face link failed (see the incident below), so we found the real org and pulled from it: Bonsai 8B GGUF [trace](../traces/lab00/11-pull-bonsai-8b-gguf.txt), Bonsai 8B MLX 1-bit [trace](../traces/lab00/12-pull-bonsai-8b-mlx.txt), and Bonsai 1.7B GGUF [trace](../traces/lab00/13-pull-bonsai-1.7b-gguf.txt). For the baseline we chose the Q4 option the lab allows: the FP16 Qwen3-8B file is 16.38 GB per the lab text, the disk had about 16 GB free [trace](../traces/lab00/01-hardware-inventory.txt), and the course also needs roughly 8.5 GB of Bonsai models, clones, and build output, so FP16 could not fit alongside the rest of the run. We pulled `Qwen3-8B-Q4_K_M.gguf` instead, 5,027,783,488 bytes on disk [trace](../traces/lab00/14-pull-qwen3-8b-q4.txt) [trace](../traces/lab00/17-model-files-on-disk.txt). After the pulls and the build, free disk was down to 3.4 GB [trace](../traces/lab00/17-model-files-on-disk.txt).

The Metal build worked as written: `cmake -B build -DGGML_METAL=ON` found the Metal framework and included the METAL backend [trace](../traces/lab00/15-cmake-configure.txt), and `cmake --build build -j` finished in about 65 seconds and produced `llama-cli` [trace](../traces/lab00/16-cmake-build.txt).

The baseline took several attempts. The first used the lab's `-m <bonsai-8b.gguf>` shape with a glob, and the glob matched two GGUF files in the repo, so llama-cli rejected the second path with `error: invalid argument` after loading Metal [trace](../traces/lab00/18-baseline-run.txt). The retries with the file named explicitly ran into the llama-cli problem described under Incident 4 below. The run that worked used `llama-completion` with the same model, prompt, and `-n 64`, and it gives the three numbers the lab asks for: the model file is 1,158,654,496 bytes on disk [trace](../traces/lab00/17-model-files-on-disk.txt), load time was 2681.32 ms, and decode ran 63 tokens in 587.70 ms at 9.33 ms per token, which is 107.20 tokens per second [trace](../traces/lab00/24-baseline-llama-completion.txt). The same run's memory breakdown previews Lab 03: llama.cpp allocated 9216 MiB of context memory, which is 9,663,676,416 bytes, exactly 65,536 tokens at the 144 KB per token Lab 03 derives; the model's 65,536 context length is in its config [trace](../traces/lab00/24-baseline-llama-completion.txt) [trace](../traces/lab02/01-mlx-model-config.txt).

## Footguns

- **Missing cmake.** A fresh Mac does not have it, so step 4 fails as written. Workaround: `brew install cmake` [trace](../traces/lab00/02-tooling-inventory.txt) [trace](../traces/lab00/04-brew-install-cmake.txt).
- **Python too new.** The system Python was 3.14.5 with no torch, transformers, or numpy. Rather than test whether the packages would install on 3.14, we used the supported 3.13. "3.11+" reads as newer is fine, and on this machine it was not a working assumption. Workaround: a venv on Homebrew's Python 3.13 [trace](../traces/lab00/02-tooling-inventory.txt) [trace](../traces/lab00/09-venv-create.txt) [trace](../traces/lab00/10-venv-pip-install.txt).
- **The FP16 baseline does not fit.** 16.38 GB against about 16 GB free disk. Workaround: the Q4 baseline the lab permits, `Qwen3-8B-Q4_K_M.gguf`, and record which one you used [trace](../traces/lab00/01-hardware-inventory.txt) [trace](../traces/lab00/14-pull-qwen3-8b-q4.txt).
- **The Bonsai GGUF repo ships the weight file twice.** `Bonsai-8B-Q1_0.gguf` and `Bonsai-8B.gguf` are both 1,158,654,496 bytes and `cmp` confirms they are byte for byte identical [trace](../traces/lab00/19-duplicate-gguf-cmp.txt). So the download pulls 2.3 GB for a 1.16 GB model, and `-m *.gguf` breaks because the glob matches two files [trace](../traces/lab00/18-baseline-run.txt). Workaround: name one file explicitly.
- **Our own mistake: shallow clones.** `--depth 1` in Lab 00 [trace](../traces/lab00/05-clone-llamacpp-fork.txt) broke Lab 06's history archaeology and cost us a `git fetch --deepen=80` later [trace](../traces/lab06/02-deepen-clone-for-archaeology.txt).

## Where the course was wrong

The README points to the Hugging Face org `PrismML`. That org does not exist: the API returns HTTP 404 for it and a model search by that author returns an empty list [trace](../traces/lab00/05-hf-org-PrismML-404.txt). The models live under `prism-ml`, which lists `prism-ml/Bonsai-8B-gguf`, `prism-ml/Bonsai-8B-mlx-1bit`, `prism-ml/Bonsai-1.7B-gguf`, and the rest [trace](../traces/lab00/06-hf-org-prism-ml-exists.txt). This is Incident 1 in [INCIDENTS.md](../INCIDENTS.md).

The lab's step 5 baseline command, `llama-cli -m <gguf> -p "..." -n 64`, does not work in the fork's current llama-cli. The tool prints `--no-conversation is not supported by llama-cli` and `please use llama-completion instead`, then starts its interactive chat UI anyway [trace](../traces/lab00/24-llamacli-spin-salvage.txt). Run non-interactively with stdin closed, it never generates and never exits: our diagnostic was still running after 240 seconds and had to be killed, its log was nothing but repeated `> ` prompt lines, and the log grew until the disk was full, which the trace shows as `No space left on device` write errors [trace](../traces/lab00/22-llama-cli-diagnostic-3.txt). The correction is to use `llama-completion` for one-shot runs, which is where our baseline numbers come from [trace](../traces/lab00/24-baseline-llama-completion.txt). This is Incident 4 in [INCIDENTS.md](../INCIDENTS.md).

## Traces

- [01-hardware-inventory.txt](../traces/lab00/01-hardware-inventory.txt): chip, memory, and free disk
- [02-tooling-inventory.txt](../traces/lab00/02-tooling-inventory.txt): missing cmake, Python 3.14 state
- [03-python-and-brew-options.txt](../traces/lab00/03-python-and-brew-options.txt): Homebrew Python versions available locally
- [04-brew-install-cmake.txt](../traces/lab00/04-brew-install-cmake.txt): installing cmake 4.3.4 via Homebrew
- [05-clone-llamacpp-fork.txt](../traces/lab00/05-clone-llamacpp-fork.txt): shallow clone of llama.cpp fork
- [05-hf-org-PrismML-404.txt](../traces/lab00/05-hf-org-PrismML-404.txt): README org returns HTTP 404
- [06-hf-org-prism-ml-exists.txt](../traces/lab00/06-hf-org-prism-ml-exists.txt): real org lists the models
- [08-clone-mlx-fork.txt](../traces/lab00/08-clone-mlx-fork.txt): shallow clone of mlx fork
- [09-venv-create.txt](../traces/lab00/09-venv-create.txt): venv on Homebrew Python 3.13
- [10-venv-pip-install.txt](../traces/lab00/10-venv-pip-install.txt): Python packages installed into venv
- [11-pull-bonsai-8b-gguf.txt](../traces/lab00/11-pull-bonsai-8b-gguf.txt): Bonsai 8B GGUF model download
- [12-pull-bonsai-8b-mlx.txt](../traces/lab00/12-pull-bonsai-8b-mlx.txt): Bonsai 8B MLX model download
- [13-pull-bonsai-1.7b-gguf.txt](../traces/lab00/13-pull-bonsai-1.7b-gguf.txt): Bonsai 1.7B GGUF model download
- [14-pull-qwen3-8b-q4.txt](../traces/lab00/14-pull-qwen3-8b-q4.txt): Q4 baseline model download
- [15-cmake-configure.txt](../traces/lab00/15-cmake-configure.txt): cmake configure with Metal backend
- [16-cmake-build.txt](../traces/lab00/16-cmake-build.txt): full build producing llama-cli
- [17-model-files-on-disk.txt](../traces/lab00/17-model-files-on-disk.txt): file sizes and remaining disk
- [18-baseline-run.txt](../traces/lab00/18-baseline-run.txt): failed baseline run, glob problem
- [19-duplicate-gguf-cmp.txt](../traces/lab00/19-duplicate-gguf-cmp.txt): cmp proves duplicate GGUF files
- [22-llama-cli-diagnostic-3.txt](../traces/lab00/22-llama-cli-diagnostic-3.txt): llama-cli spin and disk fill
- [24-llamacli-spin-salvage.txt](../traces/lab00/24-llamacli-spin-salvage.txt): llama-cli rejects the lab command
- [24-baseline-llama-completion.txt](../traces/lab00/24-baseline-llama-completion.txt): completed baseline via llama-completion
- [lab06/02-deepen-clone-for-archaeology.txt](../traces/lab06/02-deepen-clone-for-archaeology.txt): repairing the shallow clone later
