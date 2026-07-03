# Adversarial verification: notes lab04-lab08

Reviewer stance: every claim assumed wrong until a cited trace proved it.
Method: every number, filename, command, and outcome in each note was checked
against the cited trace file; every relative link was resolved from
`dogfood/notes/`; every "the course says X" claim was checked against the
actual file under `docs/`; each note was scanned for em/en dashes outside the
H1 line.

Verdict vocabulary: REFUTED (trace or course file contradicts the claim),
UNSUPPORTED (claim or citation not backed by the cited evidence),
LINK BROKEN, STYLE.

---

## lab04.md (claims checked: 21, problems found: 4)

All benchmark numbers verified against traces: smoke pp128 1735.78 / tg32
249.58 (lab04/01), Bonsai pp512 385.05 +- 2.31 / tg128 93.02 +- 3.36 and size
1.07 GiB (lab04/02), Q4 baseline pp512 349.86 +- 0.65 / tg128 40.70 +- 0.21
and size 4.68 GiB (lab04/03), speedups 1.10x / 2.29x (lab07/02), llama-cli
error text and build b88-c85e97a (lab00/24-llamacli-spin-salvage), 107.20
tok/s llama-completion decode (lab00/24-baseline-llama-completion). Course
quotes verified in docs/04-prefill-vs-decode.md: reference row 1.02x / 5.4x
(step 3), step 4 llama-cli instruction, Verify gate "decode speedup is
several times your prefill speedup". All 5 trace links resolve. No dashes
outside the H1.

1. "Our capped diagnostic produced a 1.7 GB log containing 447,476,738
   prompt lines in under five minutes, which also filled the remaining disk
   [trace lab00/24-llamacli-spin-salvage.txt]". Evidence checked: the cited
   trace contains none of these figures; it is only the banner plus repeated
   "> " prompts, with no size, line count, duration, or disk error.
   dogfood/INCIDENTS.md (Incident 4) itself concedes the 1.7 GB and
   447,476,738 figures "were measured in-session ... and the log was deleted
   during disk recovery before the measurement was trace-wrapped". The note
   presents an admittedly untraced measurement with a trace citation that
   does not contain it. Verdict: UNSUPPORTED (citation does not support the
   numbers; disk-fill is corroborated only by the uncited
   lab00/22-llama-cli-diagnostic-3.txt "No space left on device" lines).

2. "We ran all benchmarks with the GPU exclusive, meaning nothing else was
   using Metal at the time." Evidence checked: no trace shows GPU state or
   any check that Metal was otherwise idle; none of the three bench traces
   contain such evidence. Verdict: UNSUPPORTED (uncited process claim).

3. "Three earlier baseline attempts hung the same way before we found the
   cause." Evidence checked: uncited in the note. Traces
   lab00/20-, 21-, 22-llama-cli-diagnostic*.txt exist and INCIDENTS.md
   repeats the claim, but the note points at none of them. Verdict:
   UNSUPPORTED (uncited; supporting traces exist but are not linked).

4. "Our ratios are smaller than the course's reference row ... That row
   compares against FP16." Evidence checked: docs/04-prefill-vs-decode.md
   step 3 gives the row ("pp 498 vs 490 (1.02x), tg 85 vs 16 (5.4x)") but
   never states the baseline is FP16; the whitepaper it comes from is not in
   the repo. The inference is plausible (tg 16 matches the FP16 ceiling in
   docs/07) but it is not what the course file says. Verdict: UNSUPPORTED
   (minor; attribution to the course exceeds what docs/04 states).

Minor observation (no verdict): "Lab 00 allows a Q4 baseline if you record
it" conflates two files. docs/00-prerequisites.md step 3 allows "the FP16 or
4-bit Qwen3-8B baseline" but says nothing about recording which; the "record
which" instruction is docs/04-prefill-vs-decode.md step 2. Substance true,
attribution split across labs.

---

## lab05.md (claims checked: 17, problems found: 3)

Verified against traces: magic b'GGUF', version 3, 399 tensors, 32 kv;
architecture qwen3, 36 blocks, 65,536 context, 32/8 heads; dtype enums {0,
41} with 41 printed as "41(?)"; target blk.0.ffn_down.weight shape (12288,
4096); scale 0.02026367 with unique values exactly +-0.02026367; 1.125
bits/weight; 1.152 GB predicted vs 1.159 GB on disk (all lab05/01).
NotImplementedError text and the package still naming type 41 as Q1_0
(lab05/02, exit 1). C harness: block_q1_0 mirror, same 18 bytes at
DATA_START 5950368 + offset 180654720, dequantize_row_q1_0 via libggml-cpu,
16 printed values identical to the hand unpack (lab05/03). 64/128 positions
differ MSB vs LSB (lab05/01). Course quotes verified in
docs/05-weights-on-disk.md: sample uses bare np.unpackbits (step 3, MSB-first
default), the layout-confirmation warning (step 3 parenthetical), and step
5's "Dequantize the same tensor through the fork's own tooling". Links to
../bin/lab05_parse.py and all three traces resolve. No dashes outside the H1.

1. "The metadata matched whitepaper Table 1 line by line." Evidence checked:
   trace lab05/01 shows the metadata values but does not contain whitepaper
   Table 1, and the whitepaper is not in the repo (docs/primer/ has no copy).
   The cited trace cannot establish a line-by-line match against a document
   it does not contain. Verdict: UNSUPPORTED (the metadata itself is proved;
   the comparison to Table 1 is not).

2. "We wrote a parser ... that uses only `struct` and numpy, as the lab
   asks." Evidence checked: dogfood/bin/lab05_parse.py imports struct, sys,
   glob, numpy, and os. All extras are stdlib and incidental, but "only
   struct and numpy" is literally false. Verdict: REFUTED (trivially; the
   spirit of "nothing but Python's struct" plus numpy is met).

3. "41, which is the fork's Q1_0 type and is not in stock GGUF tooling."
   Evidence checked: lab05/02 proves the installed gguf package names 41 as
   Q1_0; no cited evidence shows stock/upstream GGUF tooling lacking enum 41,
   and nothing shows the installed package is the fork's. Verdict:
   UNSUPPORTED (minor; plausible but unevidenced half of the sentence).

Observation (no verdict): in lab05/03 the "MATCH: bit-exact" line is an
`echo` hardcoded into the command, not computed output. The refutation fails
anyway because both 16-value sequences are printed in the trace and are
identical, but the "MATCH" line itself is assertion, not evidence.

---

## lab06.md (claims checked: 19, problems found: 2)

Note: the annotated source (~/ithw/llama.cpp) is deleted; per instructions,
lab06/03-metal-kernel-annotation.txt was treated as the surviving evidence.
Everything the note claims about the kernel is present in that trace:
kernel_mul_mv_q1_0_f32_impl lines 3554-3618; simdgroup owns consecutive
output rows; 32 threads each owning a 16-weight slice of a 128-weight group;
packed bytes at lines 3251-3253; LSB-first mask unpack matching
dequantize_row_q1_0; `acc += select(0.0f, yl[k], bool(b0 & 0x01))`; the
identity d * (2.0f * acc - sumy) at line 3276; one multiply per 16 weights;
fp32 accumulation with simd_sum at line 3612; Q5 register-only reads, no
dequantized buffer, dequantize_q1_0 reserved for cpy/get_rows; Q4_0 contrast
(nibble masks with real multiplies). The grep results (ggml-metal.metal plus
four .cu files including mmq-hopper-q1.cu) and the single-commit shallow log
match lab06/01. `git fetch --deepen=80 origin` and the restored history
match lab06/02. Course quotes verified in docs/06-reading-the-kernel.md: the
five questions (step 2), the sketch `acc += s_g*(2b-1)*x` (the skeleton
diagram), "the commit history of the fork is itself a document" (step 1).
All three trace links resolve. No dashes outside the H1.

1. "9f31ffc adds the quantization type and CPU backend, 0eed534 adds the
   Metal backend, e380897 and 13dec14 add CUDA and Vulkan." Evidence
   checked: the verbatim git log in lab06/02 reads "9f31ffc Add Q2_0
   quantization: type definition and CPU backend", "0eed534 Add Q2_0 Metal
   backend", "e380897 cuda: Q2_0", "13dec14 vulkan: Q2_0". All four commits
   are labelled Q2_0, not Q1_0, in a note whose subject is the Q1_0 kernels
   (the log also shows an older upstream-numbered q1_0 commit, ca01960,
   implying Q1_0 predates these). The annotation trace (lab06/03 line 69)
   even rewrites 9f31ffc as "Add Q1_0/Q2_0 quantization", which does not
   match the verbatim log two traces earlier. The note's later footgun
   phrase "the full Q1_0/Q2_0 backend history" is accurate; this sentence is
   not. Verdict: UNSUPPORTED (the trace does not show these commits adding
   the Q1_0 type/backends; commit messages say Q2_0 only).

2. "Our Lab 00 `git clone --depth 1` left `git log` with one commit [trace
   lab06/01]." Evidence checked: lab06/01 proves the one-commit log but
   contains no clone command; the --depth 1 evidence lives in the uncited
   lab00/05-clone-llamacpp-fork.txt (where it is confirmed verbatim).
   Verdict: UNSUPPORTED as cited (true, but the cited trace only covers half
   the sentence; the clone trace exists and should be linked).

---

## lab07.md (claims checked: 20, problems found: 4)

Verified against traces: 273 GB/s, 1,158,654,496 and 5,027,783,488 bytes,
16.38 GB FP16 figure, ceilings 16.7 / 54.3 / 235.6 tok/s, byte ratios 4.34x
and 14.1x (lab07/01); predicted-vs-measured table, 75% and 39% utilization,
prefill ratio 1.10x, decode ratio 2.29x, ceiling-within-1.33x line
(lab07/02). Course facts verified in docs/07-bandwidth-ledger.md: 273 GB/s
M4 Pro figure and the 16.38 GB FP16 row (step 1), only FP16 and Q1_0 rows
printed (step 1), step 2's compute-side explanation, step 3's amortization
argument, step 5's ledger-page instruction. The [ledger page] link resolves
to dogfood/measurements.md, whose Lab 07 section contains the ceilings, both
measured numbers, both utilizations, and the prefill check, each row naming
a trace. Both trace links resolve. No dashes outside the H1.

1. "The Verify gate passes on both counts: the Q4 ceiling is within 1.33x of
   the measured number (the gate allows 2x), and the measured prefill ratio
   of 1.10x lands inside the 1.0 to 1.1x band the ledger predicts for
   prefill." Evidence checked: docs/07 Verify actually says (a) "Your
   predicted FP16 decode ceiling is within ~2x of measured" and (b) "the
   Bonsai:baseline ratio you predicted from pure byte-counting matches your
   measured speedup to first order." The note substitutes Q4 for FP16 in (a)
   (defensible, since no FP16 model was run) and replaces (b), the
   byte-ratio-vs-measured-speedup condition, with a prefill-band check that
   is not part of the gate. The actual condition (b) is the note's weakest
   result (predicted 4.34x vs measured 2.29x) and is never evaluated against
   the gate. Verdict: REFUTED (the note's description of the Verify gate
   does not match docs/07; "passes on both counts" is claimed against a
   rewritten gate).

2. "We could not do step 4, the energy corollary. Measuring power on macOS
   needs powermetrics, which requires sudo, and we do not have sudo."
   Evidence checked: docs/07 step 4 does not ask you to measure power. It
   says "From [WP] Table 4: ... Recompute the mWh/token from watts and your
   tok/s using [WP] D.3's formula" (energy per token = power / (3.6 x
   rate)), i.e. arithmetic on the whitepaper's published wattage and the
   note's own measured tok/s, both of which were available. No trace shows a
   powermetrics attempt or the sudo denial. Verdict: REFUTED (step 4 as
   written was doable without sudo; the stated blocker mischaracterizes the
   course step, and the sudo claim is uncited).

3. "the 1.0 to 1.1x band the ledger predicts for prefill." Evidence checked:
   docs/07 step 3 says "near-parity prefill (WP Table 10 measured
   1.0-1.13x)". The cited trace does say "~1.0-1.1x", but the trace is the
   note authors' own script echoing their own paraphrase; the course band is
   1.0-1.13x. 1.10x is inside both, so nothing turns on it. Verdict:
   UNSUPPORTED (minor misquote of the course's band, laundered through a
   self-authored trace).

4. Step 5 completeness: "we wrote the ledger page ... bandwidth, the three
   ceilings, both measured numbers, both utilizations, and the prefill
   parity check." Evidence checked: measurements.md Lab 07 section matches
   that list, but docs/07 step 5 requires "bandwidth, both ceilings, both
   measured, utilizations, prefill parity, energy math" and the energy math
   is absent (consistent with finding 2). The note's own list is accurate;
   the implication that step 5 was completed as specified is not. Verdict:
   UNSUPPORTED (minor; ledger page omits a required element, which the note
   discloses only indirectly).

---

## lab08.md (claims checked: 23, problems found: 5)

Verified against traces: layer 0 mlp.down_proj shape (1024, 3072), 3,145,728
weights; meanabs MSE 2.561e-04 / cosine 0.7925; maxabs 3.734e-03 / 0.7769;
rms 2.864e-04 / 0.7921; FP32 perplexity 4.55 and the coherent capitals
sample; 197 Linear layers in 2s; quantized perplexity 3,978,171.75 and the
degenerate "The capital of France issanssanssansbstract&t..." sample; the
874,000 factor (3,978,171.75 / 4.55 = 874,323, note says "roughly"); the
unauthenticated-Hub warning; 18-byte pack (2 scale + 16 sign bits) and
"read-back matches quantized group: True" (all lab08/03). 631 MB before /
2.5 GB after (lab08/01); retry download in 64 seconds, note says "about a
minute" (lab08/02). Course quotes verified in docs/08-quantize-a-layer.md:
step 1 quantizer and the max-abs/RMS suggestion, "Qwen3-0.6B is ideal"
(step 3), "failure mode is often qualitative" (step 3), the Verify gate
wording, step 5 bonus. dogfood/bin/lab08_quantize.py confirmed to load via
from_pretrained("Qwen/Qwen3-0.6B"). Links to ../bin/lab08_quantize.py and
all three traces resolve. No dashes outside the H1.

1. "We recovered about 2 GB by deleting the duplicate Bonsai GGUF, the mlx
   fork build tree, the llama.cpp object files, and the pip and Homebrew
   caches [trace lab08/01]." Evidence checked: the cited trace's command
   deletes ~/.cache/huggingface/hub, the Bonsai-8B.gguf file, ~/ithw/mlx/build,
   the pip cache, and runs brew cleanup. It contains no deletion of llama.cpp
   object files, and the note omits the HF cache deletion the trace does
   show. Verdict: REFUTED (one listed deletion is not in the cited trace;
   the list also misses one that is).

2. "The first Qwen3-0.6B pull died mid-flight." Evidence checked: no trace
   shows a failed pull; lab08/01 shows only disk state and cleanup, lab08/02
   only the successful retry (whose "retry" framing is the sole echo of a
   prior failure). Verdict: UNSUPPORTED (uncited, no trace of the failure).

3. "That duplicate briefly filled the disk to zero and wedged the session
   until we deleted the unused local-dir copy." Evidence checked: no cited
   or existing lab08 trace shows the disk at zero, a wedged session, or the
   deletion of the local-dir copy. The nearest evidence (the Hub warning in
   lab08/03) shows only that transformers hit the Hub. Verdict: UNSUPPORTED
   (entire incident is untraced).

4. "dogfood/bin/lab08_quantize.py, which contains the lab's step 1 quantizer
   verbatim." Evidence checked: the file's function adds a scale_kind
   parameter and an if/elif ladder folding the variants into the lab's
   function body; the meanabs branch matches the lab's lines but the
   function is not verbatim (the file's own comment hedges: "verbatim from
   the lab, plus variants"). Verdict: REFUTED (trivially; modified, not
   verbatim).

5. "We packed one group into 18 bytes ... LSB-first like the fork's
   block_q1_0 layout from Lab 05 [trace lab08/03]." Evidence checked: the
   cited trace shows the 18-byte pack and the read-back True, but contains
   no evidence of bit order; LSB-first rests on the script source and Lab
   05, neither cited for this sentence. Verdict: UNSUPPORTED (minor; the
   bit-order half of the sentence is outside the cited trace).

---

## Summary

| Note | Claims checked | Problems | REFUTED | UNSUPPORTED | LINK BROKEN | STYLE |
|---|---|---|---|---|---|---|
| lab04.md | 21 | 4 | 0 | 4 | 0 | 0 |
| lab05.md | 17 | 3 | 1 | 2 | 0 | 0 |
| lab06.md | 19 | 2 | 0 | 2 | 0 | 0 |
| lab07.md | 20 | 4 | 2 | 2 | 0 | 0 |
| lab08.md | 23 | 5 | 2 | 3 | 0 | 0 |

All 19 relative links across the five notes resolve. No em or en dashes
appear outside any H1 line. The headline numbers (benchmarks, parses,
perplexities, ceilings) all reproduce exactly from the traces; the problems
cluster in narrative claims (incident details, process assertions), citation
mismatches (numbers attributed to traces that do not contain them), and two
mischaracterizations of course text (the Lab 07 Verify gate and Lab 07 step
4).
