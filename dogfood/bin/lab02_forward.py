"""Lab 02 — one forward pass through Bonsai-8B on the MLX fork.

Steps 1-5 of docs/02-forward-pass.md, exactly.
"""
import sys
import mlx.core as mx
from mlx_lm import load

model, tokenizer = load(sys.argv[1])

# Step 2: print the skeleton (truncated print for the trace; full structure walked)
s = str(model)
print(s[:3000])
print("...[model repr truncated in trace; full length", len(s), "chars]")

# Step 3: count heads from q/k projection shapes
blk = model.model.layers[0]
qw = blk.self_attn.q_proj
kw = blk.self_attn.k_proj
def outdim(lin):
    w = lin.weight
    # quantized linear stores packed weights; use described shape
    if hasattr(lin, "scales"):
        return lin.weight.shape[0]
    return w.shape[0]
head_dim = 128
q_out, k_out = outdim(qw), outdim(kw)
print("q_proj out:", q_out, "-> query heads:", q_out // head_dim)
print("k_proj out:", k_out, "-> kv heads:", k_out // head_dim)
print("n layers:", len(model.model.layers))

# Step 4: one pass, by hand
ids = mx.array([tokenizer.encode("Memory bandwidth is the")])
logits = model(ids)
print("logits shape:", logits.shape)
last = logits[0, -1]
top = mx.argmax(last).item()
print("argmax next token:", repr(tokenizer.decode([top])))

# Step 5: softmax top-10
probs = mx.softmax(last)
idx = mx.argsort(probs)[::-1][:10]
for i in idx.tolist():
    print(f"{tokenizer.decode([i])!r:24s} p={probs[i].item():.4f}")
