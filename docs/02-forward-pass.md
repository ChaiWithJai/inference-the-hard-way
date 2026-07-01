# Lab 02 — The Forward Pass

## Objective

Run one forward pass and hold the whole architecture in your head: 36 transformer blocks, each a stack of attention and MLP, ending in a distribution over the vocabulary. No generation loop yet. One pass, one next-token distribution.

## Reading

* [IE] §2.1 Neural Networks, §2.2.1–2.2.3 (Architecture, Transformer Blocks, Attention)
* [WP] Table 1 (the spec you are about to see live: GQA 32/8, SwiGLU, RoPE, RMSNorm)

## The shape you are about to walk

```
token IDs ──▶ embedding
                 │
                 ▼
        ┌─ block 1 of 36 ────────────────┐
        │  RMSNorm                        │
        │  attention  (q,k,v,o — GQA 32/8)│   mixes info ACROSS positions
        │  RMSNorm                        │
        │  MLP        (gate,up,down —     │   transforms info PER position
        │              SwiGLU)            │
        └────────────┬────────────────────┘
                 …   ▼   × 36 identical blocks
                 RMSNorm
                 LM head
                 │
                 ▼
     one probability distribution over 151k vocab entries
```

## Steps

### 1. Load Bonsai in the MLX fork

```python
from mlx_lm import load
model, tokenizer = load("<path-to-bonsai-8b-mlx>")
```

### 2. Print the skeleton

```python
print(model)
```

Walk the output against Table 1 of the whitepaper. Find: the embedding, 36 blocks, inside each block the attention projections (q, k, v, o) and the MLP (gate, up, down — that trio is SwiGLU), the RMSNorm layers, the LM head.

### 3. Count heads

Find the shapes of the q and k projections. Divide by head dimension. Confirm 32 query heads and 8 KV heads. That 4:1 ratio is GQA, and it is a KV-cache design decision you will price in Lab 03.

### 4. One pass, by hand

```python
import mlx.core as mx
ids = mx.array([tokenizer.encode("Memory bandwidth is the")])
logits = model(ids)
print(logits.shape)            # [1, seq_len, vocab_size]
last = logits[0, -1]
top = mx.argmax(last).item()
print(tokenizer.decode([top]))
```

### 5. Look at the distribution

Softmax the last-position logits and print the top 10 tokens with probabilities. This distribution is the model's entire output. Everything else — sampling, temperature, chat — is post-processing.

## Verify

The predicted next token is sensible, and you can point at each row of whitepaper Table 1 in your printed model skeleton.

## Say it out loud

"A forward pass maps token IDs to a probability distribution over the next token. The network is 36 identical blocks: attention mixes information across positions, the MLP transforms it per position. Bonsai's architecture is unchanged Qwen3 — the novelty is entirely in how the weights inside these layers are stored and read."
