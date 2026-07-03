"""Lab 08 — naive group-wise 1-bit quantization, from scratch, and what it destroys.

Steps 1-4 (+5 bonus) of docs/08-quantize-a-layer.md. Uses Qwen3-0.6B as the
small end-to-end victim, per the lab ("Qwen3-0.6B is ideal").
"""
import time
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# ---- Step 1: the naive quantizer (verbatim from the lab, plus variants) ----
def quantize_1bit_g128(W, g=128, scale_kind="meanabs"):
    flat = W.reshape(-1, g)
    if scale_kind == "meanabs":
        scale = np.abs(flat).mean(axis=1, keepdims=True)
    elif scale_kind == "maxabs":
        scale = np.abs(flat).max(axis=1, keepdims=True)
    elif scale_kind == "rms":
        scale = np.sqrt((flat**2).mean(axis=1, keepdims=True))
    bits = (flat >= 0).astype(np.float32)
    W_hat = scale * (2*bits - 1)
    return W_hat.reshape(W.shape), scale, bits

name = "Qwen/Qwen3-0.6B"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32)
model.eval()

# ---- Step 2: hurt a real layer ----
layer = model.model.layers[0].mlp.down_proj
W = layer.weight.detach().numpy().astype(np.float32)
n = W.size - (W.size % 128)
Wt = W.flatten()[:n].reshape(-1, 128)
print(f"layer 0 mlp.down_proj shape {W.shape}, {W.size:,} weights")
for kind in ("meanabs", "maxabs", "rms"):
    What, s, b = quantize_1bit_g128(Wt, scale_kind=kind)
    mse = float(((Wt - What)**2).mean())
    a, bb = Wt.reshape(-1), What.reshape(-1)
    cos = float(np.dot(a, bb) / (np.linalg.norm(a)*np.linalg.norm(bb)))
    print(f"scale={kind:8s} MSE={mse:.3e} cosine(W, What)={cos:.4f}")

# ---- perplexity helper ----
TEXT = ("The memory wall is the point where processor speed stops mattering "
        "because data cannot arrive fast enough. In large language model "
        "inference the wall appears at decode time: every generated token "
        "requires streaming the entire set of model weights from memory to "
        "the compute units, so the achievable token rate is the memory "
        "bandwidth divided by the model size in bytes. Quantization attacks "
        "the denominator. Storing each weight in fewer bits moves fewer bytes "
        "per token, which raises the ceiling in direct proportion. The open "
        "question has always been how much precision a trained network can "
        "lose before its behavior degrades, and one bit per weight is the "
        "extreme end of that question.") * 3

def perplexity(m):
    ids = tok(TEXT, return_tensors="pt").input_ids
    with torch.no_grad():
        out = m(ids, labels=ids)
    return float(torch.exp(out.loss))

def sample(m, prompt="The capital of France is", n=60):
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = m.generate(ids, max_new_tokens=n, do_sample=False)
    return tok.decode(out[0], skip_special_tokens=True)

print("\n--- FP32 parent ---")
print("perplexity:", round(perplexity(model), 2))
print("sample:", sample(model)[:300])

# ---- Step 3: hurt the whole model ----
t0 = time.time()
count = 0
with torch.no_grad():
    for mod in model.modules():
        if isinstance(mod, torch.nn.Linear) and mod.weight.shape[1] >= 128:
            Wm = mod.weight.detach().numpy().astype(np.float32)
            g = 128
            cols = Wm.shape[1] - (Wm.shape[1] % g)
            head = Wm[:, :cols]
            What, _, _ = quantize_1bit_g128(head)
            Wm[:, :cols] = What
            mod.weight.copy_(torch.from_numpy(Wm))
            count += 1
print(f"\nquantized {count} Linear layers in {time.time()-t0:.0f}s")

print("\n--- naive 1-bit model ---")
print("perplexity:", round(perplexity(model), 2))
print("sample:", sample(model)[:300])

# ---- Step 5 bonus: pack one group to disk in Lab 05's layout, read it back ----
grp = Wt[0]
scale = np.float16(np.abs(grp).mean())
bits = (grp >= 0).astype(np.uint8)
packed = np.packbits(bits, bitorder="little")          # LSB-first, like block_q1_0
blob = scale.tobytes() + packed.tobytes()
print("\npacked group:", len(blob), "bytes (2 scale + 16 sign bits)")
s2 = np.frombuffer(blob[:2], dtype=np.float16)[0]
b2 = np.unpackbits(np.frombuffer(blob[2:], dtype=np.uint8), bitorder="little")
w2 = s2.astype(np.float32) * (2.0*b2 - 1.0)
ok = np.allclose(w2, np.float32(scale) * (2.0*bits - 1.0))
print("read-back matches quantized group:", bool(ok))
