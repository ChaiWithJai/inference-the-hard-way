# Lab 12 — Cleanup: Teach It Back

## Objective

KTHW ends by tearing down the cluster because the machines were never the point. We end by teaching, because retention *is* teaching: if you cannot rebuild the explanation from memory for someone else, you do not own it yet. Nothing new is learned here; everything learned is consolidated.

## Steps

### 1. The teach-back

Record one 25-minute talk: **"Inference the Hard Way: what a 1-bit model taught me about where AI economics actually live."** Structure it as the tutorial ran — tokenizer → forward pass → cache → bytes → kernel → ledger — whiteboard-first, no slides of prose. Target audience: a capable engineer who has never looked below the API. If they can follow it, your abstraction laddering works — and moving fluidly between altitudes is the actual skill this tutorial trains.

### 2. The two audiences, on purpose

Write two 200-word explanations of the *same fact* (decode is bandwidth-bound; 1-bit attacks bytes-moved):

* One for the skeptical ML researcher (mechanism, measurements, honest limits).
* One for the hospital CTO (fit-on-device, privacy, cost per token, risk off the balance sheet).

This is the classic interview question — "how would you talk to these two different people?" — answered in writing, with real content instead of framework.

### 3. Archive the ledger

Commit `measurements.md` final. It is your lab notebook; six months from now it is also your proof of when you knew what.

### 4. Actual cleanup

```sh
# reclaim the disk if you need it; keep the 1.7B for demos
rm <fp16-baseline-weights>   # 16 GB back
```

Keep the repo. Unlike Kelsey's VMs, this artifact appreciates.

## Verify

The teach-back recording exists, both 200-word explanations read true to their audiences, and the repo is public with README, 13 labs, measurements, capstone, and write-up.

## Say it out loud

"I learned Kubernetes by tracing every component by hand; I learned inference the same way. The stack is: tokens in, one bandwidth-bound weight-stream per token out, a cache that grows 144 KB a step, and a kernel that unpacks sign bits inline so 14× fewer bytes cross the bus. I can teach it at whatever altitude the room needs — and the repo is the receipt."
