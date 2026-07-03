# Lab 01 — how our AI ran it

The lab asks you to load the Qwen3 tokenizer, round-trip a sentence, watch rare strings fragment, and count tokens in a real prompt. Everything ran and the Verify gate passed, but the lab's own example tokenizations in step 3 do not match what the tokenizer actually produces.

## What we did

We put all four steps into one script and ran it with the venv Python from Lab 00. The whole run took 24 seconds, including the unauthenticated download of the tokenizer files from the Hugging Face Hub [trace](../traces/lab01/01-tokenizer-steps.txt).

Step 2, the round trip, worked exactly as written. The test sentence encoded to 17 integer IDs starting `[785, 10226, 8038, ...]`, the token strings showed the leading-space marker `Ġ` the way BPE tokenizers do, and `decode(encode(s))` returned the original sentence, so `round-trip equal: True` [trace](../traces/lab01/01-tokenizer-steps.txt).

Step 3, breaking it on purpose, is where the measured output disagreed with the lab text. The rare surname and the long number did fragment, but not into the pieces the lab prints. `"Bhagavathi"` came out as `['B', 'h', 'ag', 'av', 'athi']`, 5 tokens, not the lab's 3. `"1847293650"` came out as ten single-digit tokens, not the lab's 4 grouped chunks. The parts of the claim that survived measurement: `"the"` stayed whole at 1 token, `"Vipassana"` fragmented into 4 tokens, and the Sanskrit word `"श्रद्धा"` fragmented into 6 byte-level tokens [trace](../traces/lab01/01-tokenizer-steps.txt). We logged the mismatch as Incident 2 (see below) and kept going, because the point the step teaches still held.

Step 4, counting, gave us the numbers the lab wants recorded. Our roughly 500-word prompt was 550 words and encoded to 550 tokens, and a typical short reply encoded to 32 tokens [trace](../traces/lab01/01-tokenizer-steps.txt).

The Verify gate asks for two things: the round trip and the vocab size. Round trips passed for all test strings (`verify all round-trips: True`), and the vocab size is 151,643, or 151,669 counting added tokens [trace](../traces/lab01/01-tokenizer-steps.txt). Both went into measurements.md.

## Footguns

- **Unauthenticated Hub requests are rate limited.** Loading the tokenizer without a token prints a warning that unauthenticated requests get lower rate limits and slower downloads. It worked for us, but set `HF_TOKEN` if you have one [trace](../traces/lab01/01-tokenizer-steps.txt).

## Where the course was wrong

Step 3 of the lab prints `"Bhagavathi" → ["Bh", "agav", "athi"]` (3 tokens) and `"1847293650" → ["184", "729", "365", "0"]` (4 tokens) as the expected output. The Qwen3-8B tokenizer the lab tells you to load in step 1 produces `['B', 'h', 'ag', 'av', 'athi']` (5 tokens) and `['1', '8', '4', '7', '2', '9', '3', '6', '5', '0']` (10 tokens) [trace](../traces/lab01/01-tokenizer-steps.txt). Qwen3 tokenizes every digit separately, so the grouped three-digit chunks in the lab cannot come from this tokenizer, and a reader who runs the step sees output that contradicts the page and cannot tell whether their setup is broken. The larger point of the step is still true in the measured output: rare strings fragment and common words stay whole. This is Incident 2 in [INCIDENTS.md](../INCIDENTS.md).

## Traces

- [01-tokenizer-steps.txt](../traces/lab01/01-tokenizer-steps.txt): full tokenizer script run output
