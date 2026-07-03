# Lab 08 — how our AI ran it

We implemented the lab's naive group-wise 1-bit quantizer in NumPy, hurt one real layer, then hurt a whole model, and watched perplexity go from 4.55 to about four million.
The lab's point landed exactly as written.
The run itself started with a disk emergency that was partly the course's accumulated downloads and partly our own script downloading the same model twice.

## What we did

We wrote [dogfood/bin/lab08_quantize.py](../bin/lab08_quantize.py), which contains the lab's step 1 quantizer body with one addition: a `scale_kind` parameter that folds in the max-abs and RMS scale variants the lab suggests trying, so the function is the lab's plus variants rather than verbatim.

For step 2 we hurt a real layer: Qwen3-0.6B's layer-0 `mlp.down_proj`, shape 1024 by 3072, 3,145,728 weights [trace](../traces/lab08/03-quantize-a-layer.txt).
The three scale choices scored:

- meanabs: MSE 2.561e-04, cosine 0.7925 [trace](../traces/lab08/03-quantize-a-layer.txt)
- maxabs: MSE 3.734e-03, cosine 0.7769 [trace](../traces/lab08/03-quantize-a-layer.txt)
- rms: MSE 2.864e-04, cosine 0.7921 [trace](../traces/lab08/03-quantize-a-layer.txt)

The lab's default, mean absolute value, was the best of the three on both metrics.
Max-abs was an order of magnitude worse on MSE, which follows from the quantizer's definition: one outlier weight per group inflates the shared scale for the other 127.

For step 3 we hurt the whole model.
First the baseline: the FP32 parent measured perplexity 4.55 on our test text and produced a coherent list of capitals ("The capital of France is Paris. The capital of Italy is Rome. ...") [trace](../traces/lab08/03-quantize-a-layer.txt).
We then replaced the weights of 197 Linear layers with their naive 1-bit reconstruction, which took 2 seconds [trace](../traces/lab08/03-quantize-a-layer.txt).

The quantized model measured perplexity 3,978,171.75, and the same prompt degenerated immediately into "The capital of France issanssanssansbstract&t..." [trace](../traces/lab08/03-quantize-a-layer.txt).
This is the lab's "failure mode is often qualitative" made visceral: the output is not slightly worse, it is unreadable.

That satisfies the verify gate directly.
The quantized model runs and is measurably, obviously worse than its parent, and the delta is numeric: perplexity 4.55 versus 3,978,171.75, a factor of roughly 874,000 [trace](../traces/lab08/03-quantize-a-layer.txt).

Step 4's paragraph writes itself from these numbers.
Naive sign-plus-scale quantization of a trained FP16 model does not lose a few points, it loses the model.
Whatever PrismML's method does, it is what separates this wreckage from Bonsai's reported scores, because the storage format itself is the ten lines we just wrote.

For the step 5 bonus we packed one group into 18 bytes, 2 bytes of FP16 scale plus 16 bytes of sign bits, wrote it out, and read it back.
The pack and read-back are in the trace, and the read-back matched the quantized group exactly: `read-back matches quantized group: True` [trace](../traces/lab08/03-quantize-a-layer.txt).
The bit order is LSB-first in the script source ([dogfood/bin/lab08_quantize.py](../bin/lab08_quantize.py)), chosen to match the fork's `block_q1_0` layout from Lab 05.
We have now written and read the format end to end.

## Footguns

- **The disk filled up mid-lab and killed the model download.**
  By the start of this lab free space was down to 631 MB [trace](../traces/lab08/01-disk-emergency-cleanup.txt).
  The first Qwen3-0.6B pull died mid-flight; that failure was observed in-session and no trace captured it, but the retry trace below is the evidence that a retry was needed.
  The traced cleanup deleted the Hugging Face hub cache, the duplicate Bonsai-8B.gguf, and the mlx fork build tree, purged the pip cache, and ran brew cleanup, taking free space from 631 MB to 2.5 GiB [trace](../traces/lab08/01-disk-emergency-cleanup.txt).
  We also deleted the llama.cpp object files in a separate session command that was not trace-wrapped, so that deletion is reported from the session, not from a trace.
  The retry then pulled Qwen3-0.6B cleanly in about a minute [trace](../traces/lab08/02-pull-qwen3-0.6b-retry.txt).
  A disk budget stated in Lab 00 would have prevented the cliff.
- **Our own script then downloaded the model a second time.**
  The course did not cause this one; we did.
  We downloaded the model with `hf download` to a local directory [trace](../traces/lab08/02-pull-qwen3-0.6b-retry.txt), but our script loads it by model name with `from_pretrained("Qwen/Qwen3-0.6B")` ([dogfood/bin/lab08_quantize.py](../bin/lab08_quantize.py)).
  So transformers went back to the Hub, as the unauthenticated-request warning in the run output shows [trace](../traces/lab08/03-quantize-a-layer.txt), and cached a second copy under `~/.cache/huggingface`.
  As we observed in-session (no trace captured this part), that duplicate briefly filled the disk to zero and wedged the session until we deleted the unused local-dir copy.
  Pick one path: either load from the local directory, or let `from_pretrained` manage the cache and skip the explicit download.

## Traces

- [01-disk-emergency-cleanup.txt](../traces/lab08/01-disk-emergency-cleanup.txt): 631 MB free before, 2.5 GiB after removing the hub cache, the duplicate GGUF, the mlx build tree, the pip cache, and brew leftovers
- [02-pull-qwen3-0.6b-retry.txt](../traces/lab08/02-pull-qwen3-0.6b-retry.txt): successful Qwen3-0.6B download after cleanup
- [03-quantize-a-layer.txt](../traces/lab08/03-quantize-a-layer.txt): layer metrics for three scale choices, FP32 versus naive 1-bit perplexity and samples, pack and read-back
