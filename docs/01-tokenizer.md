# Lab 01 — The Tokenizer

## Objective

See that the model never touches text. Encode and decode by hand with the Qwen3 tokenizer that Bonsai inherits, and learn to count tokens — the unit every metric in this tutorial is denominated in.

## Reading

* [IE] Ch. 2 opening, §2.2 LLM Inference Mechanics (first pass)
* [WP] Table 1 (note: context length 65,536 *tokens*)

## Steps

### 1. Load the tokenizer

```python
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")
```

### 2. Round-trip a sentence

```python
ids = tok.encode("The sweet science isn't the punch. It's the eye that saw it coming.")
print(ids)
print(tok.convert_ids_to_tokens(ids))
print(tok.decode(ids))
```

### 3. Break it on purpose

Encode a rare surname, a Sanskrit word, and a long number. Watch how they fragment:

```
"Bhagavathi"  →  ["Bh", "agav", "athi"]         3 tokens for one name
"1847293650"  →  ["184", "729", "365", "0"]     numbers shatter
"the"         →  ["the"]                        common words stay whole
```

This is why any entity-detection system built on an LLM — a PII or PHI scrubber, for instance — lives or dies by tokenization: entities that split across tokens are harder to catch.

### 4. Count what matters

Count tokens in a ~500-word prompt. This is the `pp` in `pp512`. Count tokens in a typical reply. This is the `tg` in `tg128`.

## Verify

`decode(encode(s)) == s` for your test strings, and you can state the vocab size and what one token costs at generation time (one full pass of the weights — Lab 04 proves it).

## Say it out loud

"Tokenization is a separate, trained component. The model sees integer IDs, never characters. Every benchmark in the whitepaper — tg128, pp512, 65K context — is counted in these units, so fluency starts with being able to count them."
