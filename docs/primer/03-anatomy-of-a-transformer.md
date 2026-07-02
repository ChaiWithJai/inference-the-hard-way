# Primer 03 — The Anatomy of a Transformer

## The model to load

A transformer is one block, repeated a few dozen times, between an embedding layer and a final projection. Each block contains attention and an MLP. Attention makes every new token read the keys and values of every previous token, and that single fact explains why the KV cache exists and why it grows.

## From token IDs to a distribution

The model never sees text. Lab 01 shows that the tokenizer turns text into integer IDs. Here is what happens to the IDs next.

```
token IDs ──▶ embedding          each ID becomes a vector
                 │
                 ▼
        ┌─ block (× 36) ─────────────────────────────┐
        │  attention   moves info ACROSS positions   │
        │  MLP         transforms info PER position  │
        └────────────────────┬────────────────────────┘
                             ▼
                          LM head
                             │
                             ▼
        one probability distribution over the vocabulary
```

The embedding layer replaces each token ID with a vector of numbers. The 36 blocks do the work. They have the same structure and differ only in their weight values. The LM head projects the final vector onto the vocabulary, which produces one probability for every possible next token.

Note what the output is. The model produces one probability distribution over its vocabulary of about 151 thousand entries, once per step, and nothing else. Everything you know as a user, e.g., sampling and chat formatting, is post-processing on that distribution. Lab 02 has you print it.

## Why the KV cache exists

Inside each block, the division of labor is plain. The MLP transforms each position on its own. Attention is the only place where information moves between positions. Each new token computes a query, compares that query against a key from every previous token, and takes in each previous token's value in proportion to the match.

The engineering consequence follows directly. Every previous token's keys and values are needed at every step. If the runtime recomputed them each time, the work per token would grow with the length of everything generated so far. Instead, the runtime stores them. That store is the KV cache. On this model it costs about 144 KB per token, and at the full context of 65,536 tokens it reaches 9.66 GB, which is about eight times the size of Bonsai's compressed weight file. Lab 03 has you compute this by hand and watch the cache grow.

## Why researchers look past the transformer

The same mechanism has a cost. Attention keeps every token's keys and values, so the cache grows as the context grows, with no limit other than the context length. State-space models are one response to this. They keep a fixed-size running state instead of a growing cache, which trades full recall of the context for constant memory. When a researcher mentions Mamba or state-space models, this trade is the subject. The labs cover transformers only, because transformers are what is deployed today. The useful question for any architecture, old or new, is what it must store per generated token.

## Unload these misconceptions

- **The KV cache is an implementation detail.** It follows directly from how attention works. At long context it can be eight times larger than the weights, and where it lives decides serving costs. Every deployed transformer has one.
- **The model outputs words.** The model outputs one probability distribution per step. Choosing a word from it is post-processing that you control.
- **Deeper layers are special layers.** The 36 blocks have the same structure. Only the weight values differ, which is why this tutorial spends its middle labs on the weight file rather than on the code.
- **Attention is expensive because the math is exotic.** The math is matrix multiplication, the same as the rest of the network. Attention is expensive because of what must be stored, not what must be computed.

## Check the model loaded

1. What are the three structural parts of the model?
   *An embedding layer, 36 identical blocks of attention plus MLP, and an LM head.*
2. Why must the KV cache exist?
   *Each new token needs every previous token's keys and values, and recomputing them at every step costs too much.*
3. What does the model output at each step?
   *One probability distribution over the vocabulary.*
4. Why do researchers study state-space models?
   *They replace the growing cache with a fixed-size state, which trades full recall for constant memory.*
