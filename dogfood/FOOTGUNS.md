# Footguns

Friction met while running the course, recorded at the moment it happened. Each entry names the workaround and the trace that shows it. A footgun is not an error in the course. Errors in the course live in INCIDENTS.md.

## Lab 00

- **The FP16 baseline does not fit on a normal laptop disk.** The machine had about 16 GB free and the FP16 Qwen3-8B file is 16.38 GB. Lab 00 does allow a Q4 baseline, and this run used `Qwen3-8B-Q4_K_M.gguf` (5.03 GB) and recorded which, as the lab instructs. The lab could warn about disk earlier: with models, clones, and build output this run needed roughly 10 GB total. Evidence: `dogfood/traces/lab00/01-hardware-inventory.txt`.
- **A fresh Mac does not have the assumed toolchain.** `cmake` was not installed, so the Lab 00 build command fails until you install it (`brew install cmake`). Evidence: `dogfood/traces/lab00/02-tooling-inventory.txt`, `dogfood/traces/lab00/04-brew-install-cmake.txt`.
- **The system Python can be too new, not too old.** The course asks for "Python 3.11+", but the system Python here was 3.14 and it had no torch, transformers, or numpy. Rather than test wheel availability on 3.14, we used the supported path: a venv on Homebrew's Python 3.13: `/opt/homebrew/bin/python3.13 -m venv ~/ithw/venv`. "3.11+" reads as "newer is fine", and on this machine it was not a working assumption. Evidence: `dogfood/traces/lab00/02-tooling-inventory.txt`, `dogfood/traces/lab00/03-python-and-brew-options.txt`.
- **The Hugging Face org in the README is wrong**, which also breaks Lab 00 step 3 ("pull the models") for anyone who follows the link. Logged as Incident 1 in `dogfood/INCIDENTS.md`; evidence: `dogfood/traces/lab00/05-hf-org-PrismML-404.txt`, `dogfood/traces/lab00/06-hf-org-prism-ml-exists.txt`.

## Lab 00 (continued, found during the run)

- **The Bonsai GGUF repo ships the same weight file twice.** `Bonsai-8B-Q1_0.gguf` and `Bonsai-8B.gguf` are byte-identical (1,158,654,496 bytes, confirmed with `cmp`), so `hf download` pulls 2.3 GB for a 1.16 GB model, and `llama-cli -m *.gguf` breaks because the glob matches two files. Workaround: name `Bonsai-8B-Q1_0.gguf` explicitly. Evidence: `dogfood/traces/lab00/18-baseline-run.txt` (the failed glob run) and `dogfood/traces/lab00/19-duplicate-gguf-cmp.txt` (the byte-identical `cmp` check).
- **Our own footgun: `git clone --depth 1` broke Lab 06.** We shallow-cloned the forks in Lab 00 to save time, and Lab 06's "the commit history of the fork is itself a document" step then showed one commit. Fixed with `git fetch --deepen=80`. If you plan to do Lab 06's archaeology, clone with history. Evidence: `dogfood/traces/lab06/01-find-the-kernels.txt`, `dogfood/traces/lab06/02-deepen-clone-for-archaeology.txt`.

## Lab 08

- **The disk fills up mid-course.** Between the duplicate Bonsai GGUF (1.16 GB), the mlx fork build tree (469 MB), the llama.cpp object files, and Homebrew caches, free disk fell from about 16 GB at the start to 631 MB by Lab 08, and the Qwen3-0.6B download for step 3 had to be killed mid-flight. We recovered about 2 GB by deleting the duplicate GGUF, the mlx build tree, the .o files (keeping the built binaries), and the caches. If the course keeps a disk budget in Lab 00, this cliff never arrives. Evidence: `dogfood/traces/lab08/01-disk-emergency-cleanup.txt`.

## Lab 02

- **The mlx fork build silently targets the wrong Python.** Building the fork with `venv/bin/pip install ~/ithw/mlx` reported success (`dogfood/traces/lab02/03-build-mlx-fork-from-source.txt`, exit 0) but produced a broken install: in-session checks showed a `core.cpython-314-darwin.so` extension in site-packages (built for the Homebrew Python 3.14 that CMake found on PATH, not the venv's 3.13) and `import mlx.core` failing; those two observations were made in session and are not in a trace file. A PATH-pinned rebuild still yielded a module missing attributes (`dogfood/traces/lab02/04-rebuild-mlx-fork-venv-python.txt`, exit 1). The fix that worked was a clean rebuild with the build cache removed and the interpreter pinned via `CMAKE_ARGS="-DPython_EXECUTABLE=..."` with `--no-build-isolation`: `dogfood/traces/lab02/06-clean-rebuild-mlx-pinned.txt` ends with `bits=1 OK`.
- **Stock `mlx` cannot load the 1-bit model.** `pip install mlx mlx-lm` gives you an mlx whose quantizer supports 2, 3, 4, 5, 6, and 8 bits, and `bits: 1` (which the Bonsai MLX config declares) is rejected: `[quantize] The requested number of bits 1 is not supported.` The workaround is to build the PrismML mlx fork from source into the venv (`pip install ~/ithw/mlx`), which needs cmake and a long compile. Lab 00 has you clone the fork but neither Lab 00 nor Lab 02 says that the pip package will not work or that a source build is coming. Evidence: `dogfood/traces/lab02/02-pip-mlx-no-1bit.txt`, `dogfood/traces/lab02/03-build-mlx-fork-from-source.txt`.

<!-- entries are appended during the run -->
