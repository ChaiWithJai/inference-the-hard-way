# Incidents

Statements in the course that the run proved wrong. Each entry has the claim, the evidence trace, the correction, and the GitHub issue.

## Incident 1: README links a Hugging Face org that does not exist

- **Claim (README.md, Component Versions):** models live at `https://huggingface.co/PrismML`.
- **Evidence:** `dogfood/traces/lab00/` recon traces. `GET https://huggingface.co/api/organizations/PrismML/overview` returns 404, and the HF model search by author `PrismML` returns an empty list. The models exist under the org `prism-ml`, e.g., `prism-ml/Bonsai-8B-gguf` and `prism-ml/Bonsai-8B-mlx-1bit`.
- **Effect:** a reader who follows the README link cannot find the models.
- **Correction:** link `https://huggingface.co/prism-ml`.
- **GitHub issue:** https://github.com/ChaiWithJai/inference-the-hard-way/issues/1

## Incident 2: Lab 01's example tokenizations do not match the Qwen3 tokenizer

- **Claim (docs/01-tokenizer.md, step 3):** `"Bhagavathi" → ["Bh", "agav", "athi"]` (3 tokens) and `"1847293650" → ["184", "729", "365", "0"]` (4 tokens).
- **Evidence:** `dogfood/traces/lab01/01-tokenizer-steps.txt`. The Qwen3-8B tokenizer the lab tells you to load produces `['B', 'h', 'ag', 'av', 'athi']` (5 tokens) and splits the number into single digits, `['1','8','4','7','2','9','3','6','5','0']` (10 tokens). Qwen3 tokenizes each digit separately, so the grouped three-digit chunks in the lab cannot come from this tokenizer.
- **Effect:** a reader who runs step 3 sees output that contradicts the lab and cannot tell whether their setup is broken. The larger point of the step (rare strings fragment, common words stay whole) is correct.
- **Correction:** replace the example output with the real Qwen3 tokenizations, or label the block as illustrative of a different tokenizer.
- **GitHub issue:** https://github.com/ChaiWithJai/inference-the-hard-way/issues/2

## Incident 3: the KV-cache-at-full-context number does not follow from the course's own formula

- **Claim (docs/03-kv-cache.md step 1, and the Lab 03 figure in index.html):** 65,536 tokens × 144 KB ≈ **9.2 GB**, "8× the weights".
- **Evidence:** `dogfood/traces/lab03/01-kv-cache-price-grow-kill.txt`. The lab's own per-token formula (2 × 36 layers × 8 KV heads × 128 head_dim × 2 bytes = 147,456 bytes) times 65,536 tokens is **9,663,676,416 bytes = 9.66 GB** (or 9.00 GiB). 9.2 GB is not reachable from the stated inputs in either decimal or binary units. The dependent numbers inherit the error: the no-GQA figure is 38.65 GB (course says ~36.9), and the weights ratio is 8.3× (course says 8×).
- **Effect:** the lab tells the reader "compute it at full context" and the reader's correct hand calculation disagrees with the text by half a gigabyte. Our own Primer 03, written before this run, copied the 9.2 GB figure — corrected to 9.66 GB as part of this incident.
- **Correction:** 9.66 GB (9.0 GiB), ~38.7 GB without GQA, ~8.3× the compressed weights.
- **GitHub issue:** https://github.com/ChaiWithJai/inference-the-hard-way/issues/3

## Incident 4: the course's baseline command does not work in the current fork, and its failure mode fills the disk

- **Claim (docs/00-prerequisites.md step 5; docs/10 relies on the same runs):** run the baseline with `llama-cli -m <bonsai-8b.gguf> -p "The memory wall is" -n 64`.
- **Evidence:** `dogfood/traces/lab00/24-llamacli-spin-salvage.txt`. The fork's current `llama-cli` (build b88-c85e97a) prints `--no-conversation is not supported by llama-cli / please use llama-completion instead` and always starts an interactive chat session. Run non-interactively (stdin closed, as in any script or CI), it finishes the reply and then spins at full CPU printing the `> ` prompt forever: our capped diagnostic produced a 1.7 GB log containing 447,476,738 prompt lines in under five minutes and filled the remaining disk. Caveat on those two figures: they were measured in-session (`ls -lh` and `grep -c` on the log) and the log was deleted during disk recovery before the measurement was trace-wrapped, so the primary trace evidence is the prompt-spin pattern in the salvage file and the "No space left on device" write errors in `dogfood/traces/lab00/22-llama-cli-diagnostic-3.txt`. Three earlier baseline attempts hung the same way before we found the cause.
- **Effect:** a reader following Lab 00 step 5 in a terminal gets an unexpected chat UI instead of the documented one-shot generation. A reader scripting it gets a hang and, eventually, a full disk.
- **Correction:** Lab 00 and Lab 10's smoke instructions should use `llama-completion` for one-shot prompts. Lab 04's "run llama-cli interactively" step is unaffected. Separately, the spin-on-EOF behavior looks like a bug worth reporting to the fork.
- **GitHub issue:** https://github.com/ChaiWithJai/inference-the-hard-way/issues/4

<!-- entries are appended during the run -->
