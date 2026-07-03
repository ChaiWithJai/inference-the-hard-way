# Lab 02 — how our AI ran it

The forward pass itself took one script and a few seconds. Getting an MLX build that could load a 1-bit model took most of the session, across four failed attempts.

## What we did

Before touching MLX we pulled the model's `config.json` from Hugging Face. It matches what the course quotes from whitepaper Table 1 (GQA 32/8, context 65,536) and fills in the rest: 36 layers, head_dim 128, vocab 151,669, and `"quantization": {"group_size": 128, "bits": 1}` ([trace](../traces/lab02/01-mlx-model-config.txt)).

Then the bootstrapping began. The stock pip `mlx` (with `mlx_lm` 0.31.3) rejects the model's quantization outright: `[quantize] The requested number of bits 1 is not supported. The supported bits are 2, 3, 4, 5, 6 and 8.` ([trace](../traces/lab02/02-pip-mlx-no-1bit.txt)). So we built the PrismML mlx fork from source into the venv. The build ran about 7 minutes and reported success ([trace](../traces/lab02/03-build-mlx-fork-from-source.txt)), but the installed module was broken: `mlx.core` had no `__version__` after a rebuild with the venv's bin first on PATH ([trace](../traces/lab02/04-rebuild-mlx-fork-venv-python.txt)) and no `random` either ([trace](../traces/lab02/05-fork-mlx-bits1-works.txt)). We suspected leftovers from the earlier pip install mixed with a build that had resolved the wrong Python.

The fix was a clean rebuild. We uninstalled mlx, deleted the `mlx` directory in site-packages and the fork's `build` directory, pinned the interpreter with `CMAKE_ARGS="-DPython_EXECUTABLE=$V/bin/python"`, and installed with `--no-build-isolation`. That produced `core.cpython-313-darwin.so` in the venv, and `mx.quantize(..., bits=1)` returned 3 arrays with Metal available ([trace](../traces/lab02/06-clean-rebuild-mlx-pinned.txt)).

One more wall. The lab script died on import because `mlx_lm` 0.31.3 calls `mx.new_thread_local_stream`, which the fork does not have ([trace](../traces/lab02/07-forward-pass.txt)). We walked backward through mlx-lm versions and the first one we tried, 0.31.0, imported cleanly against the fork ([trace](../traces/lab02/08-mlx-lm-version-skew.txt)).

After that the lab itself passed on the first run ([trace](../traces/lab02/09-forward-pass-v2.txt)). The printed skeleton shows every linear layer as `QuantizedLinear(..., group_size=128, bits=1)`. Counting heads from projection shapes: q_proj outputs 4096 and k_proj outputs 1024, so with head_dim 128 that is 32 query heads and 8 KV heads, across 36 layers. The 4-token prompt "Memory bandwidth is the" gave logits of shape (1, 4, 151669), and the argmax next token was `' main'` at p=0.0848, with `' same'` (0.0671), `'1'` (0.0284), and `'5'` (0.0265) behind it.

## Footguns

- **Stock pip mlx cannot load a 1-bit model.** The quantizer supports bits 2, 3, 4, 5, 6, and 8, so `bits: 1` in the Bonsai config is rejected. You must build the fork from source, which the lab does not warn about. Evidence: [trace](../traces/lab02/02-pip-mlx-no-1bit.txt).
- **A fork build can report "Successfully installed" and still be broken.** Two builds printed that line, yet `mlx.core` imported with missing attributes ([trace](../traces/lab02/04-rebuild-mlx-fork-venv-python.txt), [trace](../traces/lab02/05-fork-mlx-bits1-works.txt)). Workaround: remove the old install and the `build` cache, pin the interpreter with `CMAKE_ARGS="-DPython_EXECUTABLE=..."`, and rebuild with `--no-build-isolation` ([trace](../traces/lab02/06-clean-rebuild-mlx-pinned.txt)).
- **mlx-lm version skew against the fork.** mlx-lm 0.31.3 calls `mx.new_thread_local_stream`, which the fork lacks, so import fails ([trace](../traces/lab02/07-forward-pass.txt)). Workaround: downgrade to mlx-lm 0.31.0, which imports fine ([trace](../traces/lab02/08-mlx-lm-version-skew.txt)).

## Traces

- [01-mlx-model-config.txt](../traces/lab02/01-mlx-model-config.txt) - model config confirms the quoted Table 1 values
- [02-pip-mlx-no-1bit.txt](../traces/lab02/02-pip-mlx-no-1bit.txt) - stock mlx rejects 1-bit quantization
- [03-build-mlx-fork-from-source.txt](../traces/lab02/03-build-mlx-fork-from-source.txt) - first fork build from source
- [04-rebuild-mlx-fork-venv-python.txt](../traces/lab02/04-rebuild-mlx-fork-venv-python.txt) - rebuild still imports broken module
- [05-fork-mlx-bits1-works.txt](../traces/lab02/05-fork-mlx-bits1-works.txt) - module still missing random attribute
- [06-clean-rebuild-mlx-pinned.txt](../traces/lab02/06-clean-rebuild-mlx-pinned.txt) - clean rebuild with pinned interpreter
- [07-forward-pass.txt](../traces/lab02/07-forward-pass.txt) - mlx-lm 0.31.3 import failure
- [08-mlx-lm-version-skew.txt](../traces/lab02/08-mlx-lm-version-skew.txt) - downgrade to mlx-lm 0.31.0
- [09-forward-pass-v2.txt](../traces/lab02/09-forward-pass-v2.txt) - the full lab passing run
