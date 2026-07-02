# Lab 07 — how our AI ran it

We did the ops:byte arithmetic in a few lines of Python, computed decode ceilings from bandwidth divided by bytes per token, and checked them against our Lab 04 measurements. The ceiling prediction held well; the byte-ratio speedup prediction held only to first order.

## What we did

We took the M4 Pro bandwidth spec (273 GB/s) and the real file sizes on disk: 1,158,654,496 bytes for Bonsai 8B Q1_0 and 5,027,783,488 bytes for Qwen3-8B Q4_K_M, plus the 16.38 GB FP16 figure from the lab. Dividing bandwidth by bytes per forward pass gives the decode ceilings: FP16 16.7 tok/s, Q4 54.3 tok/s, Q1_0 235.6 tok/s [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt).

The byte counting also gives speedup predictions before looking at any benchmark: the Q4 file is 4.34x larger than the Q1_0 file, and the FP16 figure is 14.1x larger, so those are the decode ceilings' ratios [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt).

Then we put predicted next to measured [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt):

| Model | Ceiling (tok/s) | Measured tg128 | Utilization |
|---|---|---|---|
| Qwen3-8B Q4_K_M | 54.3 | 40.70 | 75% |
| Bonsai 8B Q1_0 | 235.6 | 93.02 | 39% |

The course's Verify gate has two halves. Half (a) asks that the predicted FP16 decode ceiling be within about 2x of measured. We never ran an FP16 model, so the closest analogue is our Q4 baseline: ceiling 54.3 tok/s against measured 40.70 tok/s, a factor of 1.33x, which passes the within-2x bar [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). Half (b) asks that the Bonsai to baseline ratio predicted from pure byte counting match the measured speedup to first order. The pure byte ratio predicts 4.34x and we measured 2.29x, a factor of 1.9 apart, so half (b) passes only under a generous reading of "to first order", meaning within a factor of two [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). The gap has a visible cause: the Q4 baseline runs at 75% of its ceiling while the 1-bit model runs at 39%, and that utilization asymmetry eats most of the predicted byte advantage [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). We do not claim an unqualified pass.

The same ledger explains prefill. At pp512 each byte of weights read is shared across 512 tokens of work, so the workload leaves the bandwidth-bound regime and the byte saving stops mattering. The ledger therefore predicts near-parity prefill, and that is what we measured: 385.05 tok/s for Q1_0 against 349.86 tok/s for Q4, a ratio of 1.10x [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt). That sits inside the 1.0 to 1.13x prefill band the course quotes from whitepaper Table 10. One division separates the two regimes: decode pays the full byte cost per token, prefill amortizes it 512 ways.

The asymmetry the lab predicts in step 2 showed up clearly. The Q4 baseline sits at 75% of its ceiling while the 1-bit model sits at 39% of its higher ceiling. The 1-bit kernel does more arithmetic per byte because it unpacks weights inline, which pushes it toward the compute side and away from pure bandwidth limits. That matches what we saw inside the kernel in Lab 06. It is also why the measured decode speedup of 2.29x sits under the pure byte ratio of 4.34x [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt).

For step 5 we wrote the ledger page into our measurements file: bandwidth, the three ceilings, both measured numbers, both utilizations, and the prefill parity check, each row pointing at its trace [ledger page](../measurements.md). The course's step 5 list also asks for the energy math on that page; the energy result is now on the ledger page as well, with its trace.

Step 4, the energy corollary, could not be done as written, because whitepaper Table 4 is not in the repo and the public model card publishes mWh per token, not watts. So we did the step from the public data by inverting the D.3 formula: implied power = E_tg x 3.6 x rate. On M4 Pro Metal the card gives Bonsai 0.091 mWh/tok at 85 tok/s, implying 27.8 W, and the FP16 baseline 0.471 mWh/tok at 16 tok/s, implying 27.1 W, for an energy advantage of 5.2x [trace](../traces/lab07/03-energy-corollary-from-model-card.txt). The card data comes from our Lab 09 fetch [trace](../traces/lab09/01-fetch-model-card.txt). The implied draws are nearly equal, so the energy win comes almost entirely from tokens finishing faster, which is exactly the reconciliation the step teaches. One caution: the course quotes 31.9 versus 23.3 W on MLX, a different backend from these Metal llama.cpp rows, so the figures are consistent in kind but not directly comparable.

## Footguns

- The bandwidth figure in the numerator is the M4 Pro spec number, 273 GB/s, carried over from Lab 00 [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt). A spec number makes every ceiling an upper bound, so measured throughput landing below it is expected, not a red flag.
- The ceiling only counts weight bytes. KV cache reads, activations, and kernel overhead all cost extra bytes per token, which is part of why the measured 40.70 tok/s sits below the 54.3 tok/s Q4 ceiling [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt).
- Use real on-disk byte counts, not rounded gigabytes. We used the exact file sizes (1,158,654,496 and 5,027,783,488 bytes) so the ceilings are honest [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt).
- The lab only prints FP16 and Q1_0 rows. If your Lab 04 baseline is Q4, as ours is, you must add a Q4 ceiling row yourself (54.3 tok/s for us) or the comparison to measured numbers has no anchor [trace](../traces/lab07/01-bandwidth-ledger-arithmetic.txt).
- Do not expect the 1-bit model to sit as close to its ceiling as the baseline does. Ours reached 39% against the baseline's 75%, and that gap is the point of step 2, not a mistake [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt).
- Step 4 assumes you have the whitepaper's Table 4 watts, which are not in the repo, and the public model card publishes mWh per token instead. You can still do the step by inverting the D.3 formula to get implied watts from the card's energy and throughput rows [trace](../traces/lab07/03-energy-corollary-from-model-card.txt).

## Traces

- [01-bandwidth-ledger-arithmetic.txt](../traces/lab07/01-bandwidth-ledger-arithmetic.txt): ceilings for FP16, Q4, and Q1_0 from bandwidth over bytes, plus the byte-ratio predictions.
- [02-ledger-predicted-vs-measured.txt](../traces/lab07/02-ledger-predicted-vs-measured.txt): predicted versus measured table, utilizations, prefill ratio check, and the Verify gate results.
- [03-energy-corollary-from-model-card.txt](../traces/lab07/03-energy-corollary-from-model-card.txt): implied watts from the model card's mWh per token and throughput rows via the D.3 formula.
- [lab09/01-fetch-model-card.txt](../traces/lab09/01-fetch-model-card.txt): the model card fetch the energy figures come from.
