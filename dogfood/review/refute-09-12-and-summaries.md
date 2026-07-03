# Adversarial verification — labs 09–12 notes + summary documents

Verifier pass, 2026-07-02. Method: every number, filename, outcome, link, and
"the course says X" claim in scope was checked against the cited trace,
artifact, or docs/*.md file. Assumed wrong until evidence proved otherwise.
Verdicts: REFUTED (claim contradicts evidence), UNSUPPORTED (claim not
established by the cited evidence), LINK BROKEN, STYLE.

Dash rule: grep for em/en dashes outside H1 lines in lab09–12 notes found
zero occurrences. All four notes pass.

All relative links in the four notes resolve (targets under `dogfood/traces/`,
`dogfood/capstone/`, and the dogfood root all exist). All `dogfood/traces/...`
paths cited in INCIDENTS.md and FOOTGUNS.md exist. All full trace filenames
cited in measurements.md exist.

## dogfood/notes/lab09.md

Claims checked: 16. Problems found: 2 (both minor).

Verified, among others: hardware-gate quote "Do not skip the exercise; skip
only the build." and the Tables 3, 11, 12 / Appendix D.2 reference (exact in
docs/09-cross-device.md); S25 Ultra row tg128 19.6 / pp512 30.4 on llama.cpp
OpenCL with FP16 columns a dash (traces/lab09/01 line 187); denominator
1,158,654,496 bytes; ceilings 66.5 and 29.3 tok/s at 77 and 34 GB/s; 29%
utilization; 16.38 GB vs 12 GB RAM / 1.16 GB fit argument (traces/lab09/02);
75% Q4 utilization on the Mac (traces/lab07/02); the verbatim limitation
sentence "Mobile power measurement is estimated rather than hardware-metered"
(traces/lab09/01 line 265).

1. **Claim:** "our check printed PASS on exactly that criterion" (line 24).
   **Evidence checked:** traces/lab09/02 — the PASS line is
   `print('order of magnitude: PASS (ceiling 66, measured 19.6, same decade)')`,
   an unconditional print, not a computed check. The utilization (29%) is
   computed; the PASS verdict is hardcoded.
   **Verdict:** UNSUPPORTED (the trace prints PASS, but nothing in it
   *checks* the criterion; calling it "our check" overstates the evidence).

2. **Claim:** "That satisfies the verify gate for the paper path" (line 28).
   **Evidence checked:** docs/09-cross-device.md Verify: "your paper exercise
   reproduces Table 3's **iPhone rows** from bandwidth first principles". The
   run reproduced the Samsung S25 Ultra row (the only phone row in the public
   model card); no iPhone row was reproduced. The second half of the gate
   ("ledger prediction is the right order of magnitude") is satisfied.
   **Verdict:** UNSUPPORTED (partially satisfied gate claimed as satisfied;
   mitigated by the note's own Footguns entry explaining the whitepaper
   tables were unavailable).

## dogfood/notes/lab10.md

Claims checked: 22. Problems found: 2 (both citation gaps, not factual errors).

Verified, among others: nine-row table in measurements.md with 7 reproduced /
1 confirmed-in-source / 1 on-paper split; prefill 1.10x and 75% utilization
(traces/lab07/02); 1.125 bits/weight (traces/lab05/01); perplexity 4.55 →
3,978,171.75 (traces/lab08/03); 9216 MiB allocation (traces/lab00/24-baseline,
line 17) and 9216 MiB × 2^20 = 65,536 × 147,456 exactly; course reference row
pp 1.02×/tg 5.4× (docs/04-prefill-vs-decode.md line 47); "answer cold, out
loud, timed" and "Record yourself" (docs/10-smoke-test.md); all four incident
summaries match INCIDENTS.md; no traces/lab10 directory exists, as stated.

1. **Claim:** "The size reduction came out 14.1x against the file we parsed
   and sized ourselves, versus the paper's 14.2x [trace](../traces/lab05/01...)"
   (line 10).
   **Evidence checked:** traces/lab05/01 contains the 1.159 GB actual file
   size but neither the 16.38 GB FP16 figure nor the 14.1x ratio. The 14.1x
   is printed in traces/lab07/01 ("byte-ratio prediction FP16->Q1: 14.1x"),
   which the sentence does not cite (measurements.md cites both correctly).
   **Verdict:** UNSUPPORTED (number is correct but the single cited trace
   does not contain it).

2. **Claim:** "The decode shape (2.29x decode speedup versus 1.10x prefill
   speedup) reproduced against a Q4 baseline [trace](../traces/lab04/03...)"
   (line 10).
   **Evidence checked:** traces/lab04/03 contains only the raw Q4 rows
   (349.86 / 40.70); the 2.29x and 1.10x ratios are computed in
   traces/lab07/02 (and require lab04/02). Ratios are arithmetically correct.
   **Verdict:** UNSUPPORTED (cited trace supports the baseline half only;
   the quoted ratios live in an uncited trace).

## dogfood/notes/lab11.md

Claims checked: 19. Problems found: 0. **No refutations.**

Verified, among others: SSE events carry token text, top-5 with probabilities,
cache_offset/cache_bytes, itl_ms, bytes_streamed, bytes_saved_vs_fp16
(traces/lab11/01); prefill event `prompt_tokens: 11, ttft_s: 0.117`;
cache_bytes grows by exactly 147,456 per event and bytes_streamed by exactly
1,158,654,496; itl range after the first token is 10.9–12.3 ms as claimed;
tokens 0–9 spell " Explain why decode speed is set by memory bandwidth." and
token 10 restarts " Explain" (the repetition-loop admission is accurate);
screenshot traces/lab11/02 shows all four numbered surfaces live (TTFT 0.113 s,
12 ms ITL, 9.66 GB ceiling, token stream looping); capstone dir contains
exactly server.py, index.html, WRITEUP.md; run command is in server.py's
module docstring; server.py computes byte counters as token count × the
measured constants (1,158,654,496 and 147,456), matching the note's careful
wording; WRITEUP.md is four sections tying each gauge to a trace; the doc
quotes ("instrument, don't simulate", optional fifth surface "if time allows",
README/GIF/Apache "ship it" list, "clone, run one command") all match
docs/11-capstone-glass-box.md. Note that the note itself correctly reports the
0.113 s (browser/screenshot) vs 0.117 s (captured stream) split; the defect on
this point is in measurements.md, below.

## dogfood/notes/lab12.md

Claims checked: 16. Problems found: 0. **No refutations.**

Verified, among others: doc asks for a recorded 25-minute talk, tokenizer →
forward pass → cache → bytes → kernel → ledger structure, two 200-word
explanations, `rm <fp16-baseline-weights>   # 16 GB back`, "Keep the repo",
and the verify line "repo is public with README, 13 labs, measurements,
capstone, and write-up" (all exact in docs/12-cleanup-teach-back.md); the
quote "nothing new is learned here; everything learned is consolidated"
matches the doc; teach-back.md flags the recording substitution in its first
paragraph; the researcher paragraph contains 54.3/40.7, 1.16 GB per token,
93 tok/s, 1.10x, and the three stated limits; the CTO paragraph contains
fit-on-device, privacy, cost, and the clinical-evaluation caveat; the two
explanations run 207 and 200 words (within reason for "200-word"); thirteen
note files exist in dogfood/notes/. The cleanup claim is explicitly framed as
a plan written before execution, so there is nothing to refute.

## dogfood/INCIDENTS.md

Claims checked: 26. Problems found: 1 (minor).

Verified, among others: all four GitHub issue links are present (issues/1–4).
Incident 1: README.md line 53 links huggingface.co/PrismML; traces/lab00/05
shows HTTP 404 and an empty `[]` author search; traces/lab00/06 lists
prism-ml/Bonsai-8B-gguf and prism-ml/Bonsai-8B-mlx-1bit. Incident 2:
docs/01-tokenizer.md lines 35–36 carry the claimed examples; traces/lab01/01
shows ['B','h','ag','av','athi'] (5) and ten single digits. Incident 3:
docs/03-kv-cache.md line 37 says 9.2 GB / eight times the weights and
index.html lines 408/412 carry 9.2 GB — 8×; the formula check is exact
(147,456 × 65,536 = 9,663,676,416 = 9.66 GB = 9.00 GiB), 38.65 GB vs the
course's ~36.9 (docs/03 line 41), 8.34× ratio; primer 03 now reads 9.66 GB as
the incident says. Incident 4: the salvage trace shows the
"--no-conversation is not supported" message, build b88-c85e97a, and the
repeating `> ` prompt spin; traces/lab00/22 shows "No space left on device";
the 1.7 GB / 447,476,738-line figures are explicitly caveated in the entry
itself as not trace-wrapped, which is the correct standard of candor.

1. **Claim (Incident 4 header):** the `llama-cli -m <bonsai-8b.gguf> -p "The
   memory wall is" -n 64` command is attributed to "docs/00-prerequisites.md
   step 5, docs/04-prefill-vs-decode.md step 4".
   **Evidence checked:** docs/00 step 5 contains that exact command;
   docs/04 step 4 ("Feel it") says only "Run `llama-cli` interactively with a
   long pasted prompt" — the quoted one-shot command does not appear there,
   and the incident's own correction concedes Lab 04's interactive step is
   unaffected.
   **Verdict:** UNSUPPORTED (second citation is imprecise; the claim as
   quoted lives only in docs/00 step 5).

## dogfood/FOOTGUNS.md

Claims checked: 21. Problems found: 2.

Verified, among others: 16.38 GB / ~16 GB free / Q4 5.03 GB (traces/lab00/01
shows 16Gi avail; lab00/17 shows 5,027,783,488 bytes); `cmake: command not
found` and missing torch/transformers/numpy on Python 3.14.5
(traces/lab00/02); python3.13 via Homebrew (traces/lab00/03); byte-identical
duplicate GGUF, 1,158,654,496 bytes each, "cmp: files are byte-identical"
(traces/lab00/19) and the failed glob run (traces/lab00/18); shallow clone
showing one commit (traces/lab06/01) and `--deepen=80` recovering history
(traces/lab06/02); disk at 631 Mi before and 2.5 Gi after cleanup, 469M mlx
build tree (traces/lab08/01 — "recovered about 2 GB" checks out); `bits=1
FAILED: ... The supported bits are 2, 3, 4, 5, 6 and 8` (traces/lab02/02).

1. **Claim (Lab 02, first bullet):** the mis-targeted build "produced
   `core.cpython-314-darwin.so`" and "`import mlx.core` failed with
   ModuleNotFoundError".
   **Evidence checked:** grep for "314" across all nine lab02 traces returns
   zero hits; traces/lab02/03 shows only `core.cpython-313-darwin.so` (being
   removed), and no cited trace shows a ModuleNotFoundError for mlx.core.
   The cp314 artifact and the failing import are asserted but appear in no
   trace.
   **Verdict:** UNSUPPORTED (the two central facts of the entry are not in
   the cited evidence).

2. **Claim (Lab 02, first bullet):** "Workaround: rebuild with the venv's bin
   first on PATH ... Evidence: ... `lab02/04-rebuild-mlx-fork-venv-python.txt`".
   **Evidence checked:** traces/lab02/04 has `# exit: 1` — the rebuild's own
   verification snippet failed (AttributeError on `mx.__version__`), as did
   traces/lab02/05. The rebuild that actually works (bits=1 OK, metal True,
   cp313 .so listed) is traces/lab02/06-clean-rebuild-mlx-pinned.txt, which
   additionally pins `CMAKE_ARGS=-DPython_EXECUTABLE` — a stronger fix than
   the PATH-only workaround described — and is not cited.
   **Verdict:** UNSUPPORTED (cited trace shows a failing run; the successful
   fix is in an uncited trace and differs from the described workaround).

## dogfood/measurements.md

Claims checked: ~60 rows/numbers. Problems found: 3.

Verified, among others: every full trace filename cited exists; M4 Pro /
25,769,803,776 bytes / ~16 GB free (lab00/01); load 2.68 s, 107.2 tok/s over
63 tokens at 9.33 ms (lab00/24); 9216 MiB context allocation (lab00/24);
vocab 151,643/151,669, 5-token and 10-token splits, 550-token prompt, 6/6
round-trips (lab01/01); 36 layers, (1, 4, 151669), " main" p=0.0848≈0.085
(lab02/09); all Lab 03 rows including 97.3 vs 4.9 = 19.7× (lab03/01); all
Lab 05 rows including LSB-first 64/128 and the bit-exact C cross-check
(lab05/01, lab05/03); all Lab 04 bench numbers and sizes (lab04/01–03); all
Lab 07 rows (lab07/01–02); all Lab 08 rows (lab08/03); all Lab 09 rows
(lab09/01–02); the Lab 10 table's nine rows each supported by their cited
traces (including 14.1x, which is printed in lab07/01 as cited there).

1. **Claim (Lab 11 table):** "TTFT (11-token prompt) | 0.113 s |
   lab11/01-sse-event-stream.txt".
   **Evidence checked:** traces/lab11/01's prefill event reads
   `"ttft_s": 0.117`. The 0.113 s figure appears only in the browser
   screenshot, traces/lab11/02-capstone-live-screenshot.png (and in
   WRITEUP.md, which correctly attributes 0.117 to the captured stream and
   0.113 to the browser run).
   **Verdict:** REFUTED as cited (the number does not match the cited trace;
   correct citation would be lab11/02, or the row should read 0.117).

2. **Claim (Lab 00 table):** "Baseline model used | ... | lab00/hf tree
   listing + FOOTGUNS.md".
   **Evidence checked:** "lab00/hf tree listing" is not a file under
   dogfood/traces/lab00/. The substance (Qwen3-8B-Q4_K_M.gguf at
   5,027,783,488 bytes = 5.03 GB) is fully supported by
   lab00/17-model-files-on-disk.txt, which is not named.
   **Verdict:** LINK BROKEN (cited trace path does not exist; a valid one
   does).

3. **Claim (Lab 04 heading):** "llama-bench, exclusive GPU".
   **Evidence checked:** traces/lab04/02 and /03 record the plain llama-bench
   commands (backend MTL,BLAS); nothing in either trace evidences exclusive
   GPU use.
   **Verdict:** UNSUPPORTED (run-condition claim not checkable from the
   cited traces; low severity).

## Totals

| File | Claims checked | Problems |
|---|---|---|
| notes/lab09.md | 16 | 2 UNSUPPORTED (minor) |
| notes/lab10.md | 22 | 2 UNSUPPORTED (citation gaps) |
| notes/lab11.md | 19 | 0 |
| notes/lab12.md | 16 | 0 |
| INCIDENTS.md | 26 | 1 UNSUPPORTED (minor) |
| FOOTGUNS.md | 21 | 2 UNSUPPORTED |
| measurements.md | ~60 | 1 REFUTED, 1 LINK BROKEN, 1 UNSUPPORTED |

No dash-rule violations in any of the four notes. All four GitHub issue links
present in INCIDENTS.md. Every cited trace file and note link target exists.
