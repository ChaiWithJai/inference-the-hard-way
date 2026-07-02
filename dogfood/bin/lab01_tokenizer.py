"""Lab 01 — The Tokenizer. Steps 1-4 exactly as written in docs/01-tokenizer.md."""
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")

# Step 2: round-trip
s = "The sweet science isn't the punch. It's the eye that saw it coming."
ids = tok.encode(s)
print("ids:", ids)
print("tokens:", tok.convert_ids_to_tokens(ids))
print("decoded:", tok.decode(ids))
print("round-trip equal:", tok.decode(ids) == s)

# Step 3: break it on purpose (the lab's three cases)
for case in ["Bhagavathi", "1847293650", "the"]:
    t = tok.convert_ids_to_tokens(tok.encode(case))
    print(f"{case!r} -> {t} ({len(t)} tokens)")

# Sanskrit word (lab says "a Sanskrit word")
for case in ["Vipassana", "श्रद्धा"]:
    t = tok.convert_ids_to_tokens(tok.encode(case))
    print(f"{case!r} -> {t} ({len(t)} tokens)")

# Step 4: count what matters. ~500-word prompt (build one deterministically).
prompt = " ".join(["memory bandwidth sets the decode speed limit for large language models"] * 50)
print("~500-word prompt words:", len(prompt.split()))
print("~500-word prompt tokens:", len(tok.encode(prompt)))
reply = ("The decode phase reads the entire weight file for every generated token, "
         "so the memory bus, not the compute units, sets the speed limit at batch size one.")
print("typical reply tokens:", len(tok.encode(reply)))

# Verify gate: decode(encode(s)) == s for test strings + vocab size
tests = [s, "Bhagavathi", "1847293650", "the", "Vipassana", "श्रद्धा"]
print("verify all round-trips:", all(tok.decode(tok.encode(x)) == x for x in tests))
print("vocab size:", tok.vocab_size, "(len incl. added tokens:", len(tok), ")")
