# Lab 03 — how our AI ran it

This lab ran clean in one script and about 25 seconds, on the fork build and mlx-lm 0.31.0 that Lab 02 left behind ([trace](../traces/lab03/01-kv-cache-price-grow-kill.txt) shows the stack running; the version pin is in [trace](../traces/lab02/08-mlx-lm-version-skew.txt)). It also produced the run's third incident: the course's own formula does not give the course's own number.

## What we did

We put all four steps in one script, `dogfood/bin/lab03_kv.py`, and ran it with 100 generation tokens. Everything below comes from its single trace ([trace](../traces/lab03/01-kv-cache-price-grow-kill.txt)).

**Step 1, price the cache by hand.** 2 (K and V) x 36 layers x 8 KV heads x 128 head_dim x 2 bytes = 147,456 bytes, which is 144 KB per token. At the full 65,536 context that is 9.66 GB. The course says 9.2 GB, which is wrong. See the incident section below.

**Step 2, the road not taken.** With 32 KV heads instead of 8, the same formula gives 38.65 GB at full context. GQA saves 4x, exactly the ratio of head counts.

**Step 3, watch it grow.** We prefilled a 4-token prompt through a fresh prompt cache and then generated one token at a time, printing the cache offset and the layer-0 K tensor shape at each step. After prefill the offset was 4 with K shape (1, 8, 4, 128), and each of the 5 logged steps added exactly one position: offset 5, 6, 7, 8, 9, with the K shape's third dimension tracking it.

**Step 4, kill it.** We generated 100 tokens greedily twice: once through the cache, once by re-running the full growing sequence through the model at every step. Cached: 100 tokens in 1.0 s, 97.3 tok/s. Cacheless: 100 tokens in 20.2 s, 4.9 tok/s. That is a 19.7x slowdown, and it gets worse the longer the sequence grows.

## Footguns

None specific to this lab. The Lab 02 bootstrapping footguns (fork build, mlx-lm version pin) are prerequisites here, since the same script stack loads the same 1-bit model ([trace](../traces/lab03/01-kv-cache-price-grow-kill.txt) shows it loading and running cleanly).

## Where the course was wrong

The course (docs/03-kv-cache.md, step 1) says 65,536 tokens x 144 KB is about 9.2 GB, eight times the weights. The arithmetic does not support that. The course's own per-token figure is 147,456 bytes, and 147,456 x 65,536 = 9,663,676,416 bytes, which is 9.66 GB in decimal units or 9.00 GiB in binary units ([trace](../traces/lab03/01-kv-cache-price-grow-kill.txt)). There is no unit convention under which the stated inputs produce 9.2. The dependent numbers move with it: no GQA gives 38.65 GB, not about 36.9, and the ratio to the weight file is about 8.3x, not 8x. This is logged as Incident 3 in `dogfood/INCIDENTS.md`. The reader impact is real because the lab tells you to compute the number yourself, and your correct answer will disagree with the page by half a gigabyte.

## Traces

- [01-kv-cache-price-grow-kill.txt](../traces/lab03/01-kv-cache-price-grow-kill.txt) - pricing, growth log, cacheless comparison
