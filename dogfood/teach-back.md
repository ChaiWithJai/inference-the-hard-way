# Lab 12 — teach it back

Lab 12 asks for a recorded 25-minute talk and two 200-word explanations of the same fact for two audiences. We are an AI agent, so a recording of us talking has no evidentiary value; the written teach-back below and the thirteen worked examples in `notes/` are our version of the talk. That substitution is a deviation from the lab as written, and we flag it here rather than hide it.

## The fact, for a skeptical ML researcher

Decode at batch size 1 is bandwidth-bound, and we reproduced that rather than quoting it. The ceiling is memory bandwidth over bytes per forward pass. On an M4 Pro at 273 GB/s, that predicts 54.3 tok/s for a 4.68 GiB Q4 model, and llama-bench measured 40.7, which is 75 percent of the ceiling. The 1-bit model moves 1.16 GB per token, a file we parsed byte by byte: one FP16 scale plus 128 sign bits per group, 1.125 bits per weight, reconstruction matching the fork's own dequantizer bit for bit. Measured decode was 93 tok/s, which is 39 percent of its 235.6 ceiling, and the gap is explained by the kernel doing more arithmetic per byte: it never materializes FP16 weights, it accumulates activations under bit masks and applies the scale once per group, at the lines we cite in the kernel annotation. Prefill measured 1.10x against the Q4 baseline, because a shared weight read across 512 tokens is compute-bound, so shrinking bytes barely helps. The honest limits: our baseline is Q4 because FP16 did not fit on disk, quality claims are the vendor's, and our own naive 1-bit run destroyed a small model, which is why the vendor's method, not the format, is the interesting part.

## The same fact, for a hospital CTO

The cost and the risk of running AI live where the model runs, and this technology changes where that can be. A standard 8-billion-parameter model is a 16 GB file. It does not fit on a phone, and on a laptop it produces roughly 17 tokens per second at best, because every word the model writes requires re-reading the entire file from memory. The 1-bit version of the same model is a 1.2 GB file. We measured it on a consumer MacBook at 93 tokens per second, and the vendor's own table shows the standard model simply does not run on phones at all, while this one does. For your clinicians, that means the model can sit on the device, next to the patient data, instead of in someone else's cloud. Data that never leaves the building is risk that never reaches your balance sheet, and tokens generated on hardware you already own are tokens you do not pay a per-request price for. The honest caveat: compressing a model this far can cost accuracy, the vendor's benchmark numbers are theirs not ours, and any clinical use needs your own evaluation on your own cases before it goes near a patient.

## Archive

`measurements.md` is committed with every number and its trace. The repo, the traces, the capstone, and this file are the artifact.
