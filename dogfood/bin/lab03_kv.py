"""Lab 03 — the KV cache: price it, watch it grow, kill it.

Steps 1-4 of docs/03-kv-cache.md.
"""
import sys, time
import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache

model, tokenizer = load(sys.argv[1])
N_GEN = int(sys.argv[2]) if len(sys.argv) > 2 else 200

# Step 1: price the cache by hand
layers, kv_heads, head_dim, bpe = 36, 8, 128, 2
per_tok = 2 * layers * kv_heads * head_dim * bpe
print(f"bytes/token = 2*{layers}*{kv_heads}*{head_dim}*{bpe} = {per_tok} "
      f"({per_tok/1024:.0f} KB)")
full = 65536 * per_tok
print(f"at 65,536 context: {full/1e9:.2f} GB")

# Step 2: the road not taken (no GQA: 32 kv heads)
no_gqa = 2 * layers * 32 * head_dim * bpe * 65536
print(f"without GQA (32 kv heads): {no_gqa/1e9:.2f} GB -> GQA saves {no_gqa/full:.0f}x")

# Step 3: watch it grow
prompt = mx.array([tokenizer.encode("The memory wall is")])
cache = make_prompt_cache(model)
logits = model(prompt, cache=cache)
print("after prefill: cache[0].offset =", cache[0].offset,
      "K shape:", cache[0].state[0].shape)
tok = mx.argmax(logits[0, -1]).item()
for step in range(5):
    logits = model(mx.array([[tok]]), cache=cache)
    tok = mx.argmax(logits[0, -1]).item()
    print(f"step {step+1}: offset={cache[0].offset} K shape={cache[0].state[0].shape}")

# Step 4: kill it. cached vs cacheless generation of N_GEN tokens
ids = tokenizer.encode("The memory wall is")
t0 = time.time()
cache = make_prompt_cache(model)
logits = model(mx.array([ids]), cache=cache)
tok = mx.argmax(logits[0, -1]).item()
seq = ids + [tok]
for _ in range(N_GEN - 1):
    logits = model(mx.array([[tok]]), cache=cache)
    tok = mx.argmax(logits[0, -1]).item()
    mx.eval(logits)
    seq.append(tok)
t_cached = time.time() - t0
print(f"cached: {N_GEN} tokens in {t_cached:.1f}s = {N_GEN/t_cached:.1f} tok/s")

t0 = time.time()
seq2 = list(ids)
for _ in range(N_GEN):
    logits = model(mx.array([seq2]))         # full re-run, no cache
    tok = mx.argmax(logits[0, -1]).item()
    mx.eval(logits)
    seq2.append(tok)
t_nocache = time.time() - t0
print(f"cacheless: {N_GEN} tokens in {t_nocache:.1f}s = {N_GEN/t_nocache:.1f} tok/s")
print(f"slowdown: {t_nocache/t_cached:.1f}x")
