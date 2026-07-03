# Adversarial verification: dogfood notes lab00 through lab03

Method: every number, filename, command, and outcome in each note was checked
against the cited trace file; every trace link was resolved relative to
dogfood/notes/; every "the course says X" claim was checked against the actual
course file (docs/00-prerequisites.md, docs/01-tokenizer.md,
docs/02-forward-pass.md, docs/03-kv-cache.md, README.md, dogfood/INCIDENTS.md,
dogfood/measurements.md). Verdicts: REFUTED (trace or course contradicts the
claim), UNSUPPORTED (no cited evidence establishes the claim), LINK BROKEN,
STYLE (dash rule).

## lab00.md (41 claims checked, 3 problems)

All 24 trace links resolve, including the cross-lab link to
../traces/lab06/02-deepen-clone-for-archaeology.txt and ../INCIDENTS.md.
Verified against traces: M4 Pro / 24 GB / 25,769,803,776 bytes / 16Gi free
(01); cmake not found, Python 3.14.5, missing torch/transformers/numpy (02);
Homebrew python3.13 available (03); cmake 4.3.4 (04); both clones with
`--depth 1` (05, 08); PrismML HTTP 404 and empty author search (05-hf);
prism-ml listing the three named repos (06); venv on
/opt/homebrew/bin/python3.13 (09); pip install of the six listed packages
(10); the three Bonsai pulls from prism-ml (11, 12, 13); Qwen3-8B-Q4_K_M pull
(14); "Metal framework found" and "Including METAL backend" (15); build start
03:59:07 to end 04:00:12, 65 seconds, llama-cli linked (16); 5,027,783,488
bytes Q4 file, 1,158,654,496-byte Bonsai files twice, 3.4Gi free after (17);
`error: invalid argument` on the second glob-matched path after Metal init
(18); cmp byte-identical, 2 x 1,158,654,496 = 2.32 GB downloaded (19);
"STILL RUNNING after 240s, killing", `> ` prompt lines, "No space left on
device" (22); "--no-conversation is not supported by llama-cli" and "please
use llama-completion instead" followed by the interactive UI (24-salvage);
load 2681.32 ms, eval 587.70 ms / 63 runs, 9.33 ms per token, 107.20 tok/s,
context 9216 MiB = 9,663,676,416 bytes = 65,536 x 147,456 (24-completion,
arithmetic recomputed). Course claims verified: docs/00-prerequisites.md cites
"M4 Pro 273 GB/s" from Apple's spec sheet (line 21), step 4 is the cmake
build, step 5 is `llama-cli -m <bonsai-8b.gguf> -p "The memory wall is" -n
64`, the FP16 figure 16.38 GB appears in "Say it out loud"; README.md line 53
links https://huggingface.co/PrismML and line 57 says "Python 3.11+";
INCIDENTS.md headings 1 and 4 match; measurements.md records 273 GB/s. No
em/en dashes outside the H1.

1. Claim (Footguns): "The system Python was 3.14.5 with no torch,
   transformers, or numpy, and PyTorch had no wheel for it." Evidence
   checked: cited traces 02-tooling-inventory.txt, 09-venv-create.txt,
   10-venv-pip-install.txt. Trace 02 shows only ModuleNotFoundError for the
   three packages; no trace shows a pip attempt against Python 3.14 failing
   for lack of a wheel. The 3.13 venv install succeeding (trace 10) does not
   prove 3.14 would fail. Verdict: UNSUPPORTED (the "no wheel" half only).

2. Claim (What we did / Footguns): "the FP16 Qwen3-8B file is 16.38 GB per
   the lab text and the disk had about 16 GB free ... so it could not fit."
   Evidence checked: trace 01 shows `df -h` reporting 16Gi available, which
   is 17.18 GB in the decimal units the 16.38 GB figure uses, so the file
   alone would technically have fit at that moment. The conclusion is only
   sound once the other required pulls (about 8.5 GB of Bonsai models) and
   the build are counted, which the note does not say. Verdict: UNSUPPORTED
   as stated (unit-mixed comparison; the practical conclusion is defensible
   but the stated arithmetic is not what the trace shows).

3. Claim (What we did): "llama.cpp allocated 9216 MiB of context memory at
   the model's default context." Evidence checked:
   24-baseline-llama-completion.txt shows the 9216 MiB context line but is a
   `tail -12` and never prints n_ctx, so "default context" of 65,536 is an
   inference. The arithmetic (9216 MiB = 65,536 x 147,456 bytes exactly) and
   the model config captured in lab02/01-mlx-model-config.txt
   (max_position_embeddings 65536) corroborate it, but the cited trace does
   not contain it. Verdict: UNSUPPORTED (minor; corroborated indirectly, not
   by the citation).

Also checked and NOT refuted, for the record: "the log was nothing but
repeated `> ` prompt lines" rests on a tail -4 plus empty greps for
offload/perf lines in trace 22; that is thin but consistent, and the trace
affirmatively shows no generation output, so it stands.

## lab01.md (17 claims checked, 1 problem)

Both links (../traces/lab01/01-tokenizer-steps.txt, ../INCIDENTS.md) resolve.
Verified against the trace: 17 ids beginning [785, 10226, 8038] (counted: 17);
`Ġ` markers; `round-trip equal: True`; 'Bhagavathi' -> ['B','h','ag','av',
'athi'] 5 tokens; '1847293650' -> ten single digits; 'the' 1 token;
'Vipassana' 4 tokens; Sanskrit word 6 tokens; 550 words / 550 tokens; reply
32 tokens; `verify all round-trips: True`; vocab 151643 with 151669 including
added tokens; HF_TOKEN rate-limit warning present; run duration start
03:52:34Z to end 03:52:58Z = 24 seconds exactly. Course claims verified:
docs/01-tokenizer.md step 1 loads "Qwen/Qwen3-8B", step 3 really prints
`"Bhagavathi" → ["Bh", "agav", "athi"]` (3 tokens) and `"1847293650" →
["184", "729", "365", "0"]`, and the Verify gate asks for the round trip and
the vocab size. Incident 2 heading in INCIDENTS.md matches. No em/en dashes
outside the H1.

1. Claim (What we did): "The whole run took 24 seconds, most of it the
   unauthenticated download of the tokenizer files." Evidence checked: the
   trace confirms 24 seconds and the unauthenticated-request warning, but
   contains no timing breakdown attributing "most of it" to the download.
   Verdict: UNSUPPORTED ("most of it" only; the 24 seconds and the warning
   are proven).

## lab02.md (27 claims checked, 1 problem)

All 9 trace links resolve. Verified against traces: config.json values 36 /
32 / 8 / 128 / 151669 / 65536 / {group_size 128, bits 1} (01); stock stack
mlx_lm 0.31.3 and the exact rejection string "[quantize] The requested number
of bits 1 is not supported. The supported bits are 2, 3, 4, 5, 6 and 8." (02);
fork source build 03:54:24Z to 04:01:51Z, 7m27s, "Successfully installed"
("about 7 minutes" accepted under "about", though 7.5 would be closer) (03);
rebuild with venv bin first on PATH then AttributeError: no `__version__`
(04); AttributeError: no `random` (05); clean rebuild with pip uninstall,
site-packages and build dir removal, CMAKE_ARGS="-DPython_EXECUTABLE=...",
--no-build-isolation, core.cpython-313-darwin.so present, "bits=1 OK, 3
arrays; metal: True" (06); import death at `mx.new_thread_local_stream` in
mlx_lm/generate.py (07); mlx-lm 0.31.0 first tried and "imports OK against
fork mlx" (08); exit 0 first run, QuantizedLinear(..., group_size=128,
bits=1) throughout, q_proj 4096 / k_proj 1024 -> 32 and 8 heads, 36 layers,
logits (1, 4, 151669), argmax ' main' p=0.0848 and ' same' 0.0671, '1'
0.0284, '5' 0.0265 (09). The prompt "Memory bandwidth is the" is not printed
in trace 09, but docs/02-forward-pass.md step 4 hard-codes that prompt in the
lab code and the logits second dimension is 4, so the claim stands. No em/en
dashes outside the H1.

1. Claim (What we did): "It matches Table 1: 36 layers, 32 attention heads,
   8 KV heads, head_dim 128, vocab 151,669, max position 65,536, and
   quantization {group_size 128, bits 1}." Evidence checked: the config
   values themselves are all in trace 01. But Table 1 belongs to the [WP]
   whitepaper, which is not in the repository; the course files only quote
   Table 1 as "GQA 32/8, SwiGLU, RoPE, RMSNorm" (docs/02) and "GQA 32/8,
   context 65,536" (docs/03). head_dim, vocab size, and the quantization
   block cannot be checked against any Table 1 in this repo. Verdict:
   UNSUPPORTED (the "matches Table 1" comparison for the fields the course
   never quotes; consistent with the subset the course does quote).

## lab03.md (19 claims checked, 1 problem)

Both links (../traces/lab03/01-kv-cache-price-grow-kill.txt appears twice
plus once in the trace list) resolve. Verified against the trace:
"bytes/token = 2*36*8*128*2 = 147456 (144 KB)"; "at 65,536 context: 9.66 GB";
"without GQA (32 kv heads): 38.65 GB -> GQA saves 4x"; prefill offset 4 with
K shape (1, 8, 4, 128); steps at offsets 5 through 9 with the third dimension
tracking; "cached: 100 tokens in 1.0s = 97.3 tok/s"; "cacheless: 100 tokens
in 20.2s = 4.9 tok/s"; "slowdown: 19.7x"; run duration 04:23:30Z to
04:23:55Z = 25 seconds ("about 25 seconds"); script path
dogfood/bin/lab03_kv.py in the trace command. Arithmetic recomputed:
147,456 x 65,536 = 9,663,676,416 bytes = 9.66 GB decimal = 9.00 GiB exactly;
no-GQA 589,824 x 65,536 = 38.65 GB; ratio to the 1,158,654,496-byte weight
file = 8.34x ("about 8.3x"); 32/8 = 4. The "no unit convention gives 9.2"
claim survives a search: decimal gives 9.66, binary gives 9.00 GiB, and even
the wrong-unit mix (144,000 bytes x 65,536) gives 9.44 GB / 8.79 GiB, never
9.2. Course claims verified: docs/03-kv-cache.md step 1 really says "65,536
tokens × 144 KB ≈ 9.2 GB ... eight times larger than Bonsai's entire weight
file (1.15 GB)" and step 2 really says "~36.9 GB". Incident 3 heading in
INCIDENTS.md matches. (Corroborating find: docs/primer/03 says 9.66 GB,
contradicting docs/03's own 9.2 and agreeing with the note.) No em/en dashes
outside the H1.

1. Claim (opening / Footguns): "This lab ran clean ... on the fork build and
   mlx-lm 0.31.0 that Lab 02 left behind ([trace lab03/01])." Evidence
   checked: the cited trace shows the same venv Python loading and running
   the 1-bit model cleanly, which requires the fork build, but it never
   prints an mlx or mlx-lm version, so "mlx-lm 0.31.0" specifically is not
   in the citation (it is established only by lab02/08 in a different lab's
   trace set). Verdict: UNSUPPORTED (minor; the citation proves "same stack
   works", not the version number).

Observation, not a refutation: docs/03 step 4 asks for 200 tokens; the note
openly says it ran 100 and never claims otherwise.

## Totals

| Note | Claims checked | Problems found | Verdicts |
|---|---|---|---|
| lab00.md | 41 | 3 | 3 UNSUPPORTED |
| lab01.md | 17 | 1 | 1 UNSUPPORTED |
| lab02.md | 27 | 1 | 1 UNSUPPORTED |
| lab03.md | 19 | 1 | 1 UNSUPPORTED |

No REFUTED verdicts: every concrete number, command, filename, and course
quotation checked out exactly against its trace or course file. No broken
links (all 36 distinct link targets exist). No dash violations outside H1
lines. All six problems are claims whose cited evidence does not fully
establish them, not claims contradicted by evidence.
