# Lab 03 — The KV Cache

## Objective

The topic every inference engineer will tell you is extremely important. Understand exactly what is cached, why generation is impossible at speed without it, price its memory by hand, and watch it grow token by token.

## Reading

* [IE] §5.3 Caching (all of it: prefix caching, KV re-use, where the cache lives, long context)
* [WP] Table 1 (GQA 32/8, context 65,536), Appendix D.1 (the two phases)

## The idea in three sentences

Attention requires every new token to look at the keys and values of all previous tokens. Without a cache you would recompute all of them for every generated token — O(n²) work per token. The KV cache stores them once, so each step computes K and V only for the newest token and reads the rest from memory.

```
step 1:  [K,V]₁                                  compute 1, read 0
step 2:  [K,V]₁ [K,V]₂                           compute 1, read 1
step 3:  [K,V]₁ [K,V]₂ [K,V]₃                    compute 1, read 2
  ...
step n:  [K,V]₁ [K,V]₂ [K,V]₃ ... [K,V]ₙ         compute 1, read n−1
         └── the cache: +144 KB per step, every layer ──┘
```

## Steps

### 1. Price the cache by hand

For Qwen3-8B-class architecture, per token:

```
bytes/token = 2 (K and V) × layers × kv_heads × head_dim × bytes_per_element
            = 2 × 36 × 8 × 128 × 2 (FP16)
            = 147,456 bytes ≈ 144 KB per token
```

Now compute it at full context: 65,536 tokens × 144 KB ≈ **9.66 GB**. Sit with that: the cache at max context is about 8.3 times larger than Bonsai's entire weight file (1.15 GB).

### 2. Price the road not taken

Recompute the same figure with 32 KV heads instead of 8 (i.e., no GQA): ~38.65 GB. GQA is a 4× cache reduction bought at architecture time. This is why Table 1 lists "32 query / 8 KV heads" — it is a memory decision, not a trivia fact.

### 3. Watch it grow

In the MLX fork, run generation step by step and log the cache:

```python
from mlx_lm.models.cache import make_prompt_cache
cache = make_prompt_cache(model)
# generate token-by-token, printing cache[0].offset and the K tensor shape each step
```

Confirm: shape grows by exactly one position per generated token, in every layer.

### 4. Kill it

Generate 200 tokens with the cache, time it. Then force cacheless generation (re-run the full forward pass over the whole growing sequence each step) and time 200 tokens. Record the ratio.

## Verify

Your measured per-token cache growth matches your hand calculation within rounding, and the cacheless run is dramatically slower with a gap that widens as the sequence grows.

## Going further

**Go deeper.** The whitepaper's Table 1 lists "32 query heads, 8 key and value heads," and this lab's own text calls that pairing a memory decision, not a trivia fact. Read [IE] section 5.3 on prefix caching and reuse of the key and value cache. The gap between a cached run and a cacheless run, 97.3 tokens per second against 4.9 tokens per second in this lab's own measurements, is the reason a serving system exists at all. Write three sentences. State what a prefix cache saves, state who pays for keeping it around, and state why section 5.3 says the place where the cache lives decides the economics.

**Extension rep.** Price the cache for Llama-3-70B, using 80 layers, 8 key and value heads, and a head dimension of 128, at 8,000 tokens of context. Then answer, in one sentence, why a model roughly nine times larger than Bonsai ends up with a cache only about 2.2 times larger per token. The cache size depends on the number of layers times the key and value heads times the head dimension, not on the model's total parameter count.

Record the result and your self-rating in [SELF-ASSESSMENT.md](../SELF-ASSESSMENT.md).

## Say it out loud

"The KV cache stores each token's keys and values so attention never recomputes the past. It costs about 144 KB per token on this model — at 65K context that is 9.66 GB, about 8.3 times the compressed weights. That is why it is a first-class engineering object: GQA cuts it 4×, and at serving scale, where the cache lives and how it is reused decides your economics. Bonsai compresses the weights 14×, which makes the cache the next wall — and that is the road to their bit-width roadmap."
