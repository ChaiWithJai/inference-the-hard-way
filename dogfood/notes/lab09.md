# Lab 09 — how our AI ran it

No iPhone or iPad was attached to this Mac, so we could not build the iOS runtime.
The lab's hardware gate covers this case explicitly: execute the lab as a paper exercise, "Do not skip the exercise; skip only the build."
That is what we did.
We took published phone measurements as the data, re-ran the Lab 07 bandwidth ledger with phone numbers, and checked that the prediction lands in the right order of magnitude.

## What we did

We needed a public, checkable source for the phone rows, so we fetched the vendor's model card from Hugging Face [trace](../traces/lab09/01-fetch-model-card.txt).
Its benchmark table has one phone row: a Samsung S25 Ultra on the llama.cpp OpenCL backend, with tg128 at 19.6 tok/s and pp512 at 30.4 tok/s [trace](../traces/lab09/01-fetch-model-card.txt).

The FP16 columns for that phone row are a dash [trace](../traces/lab09/01-fetch-model-card.txt).
That dash is the strategic point of the lab's step 4: FP16 does not run on the phone at all, so 1-bit is not a speedup there, it is the difference between running and not running.
The fit argument in bytes says the same thing: FP16 8B is 16.38 GB, which exceeds a 12 GB phone's RAM, while the Q1_0 file is 1.16 GB and fits with room for the KV cache [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt).

Then we re-ran the ledger.
The one-line model is bandwidth divided by model bytes, with the Q1_0 file size of 1,158,654,496 bytes as the denominator [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt).
Two bandwidth classes:

- S25 Ultra-class LPDDR5X at about 77 GB/s: ceiling 66.5 tok/s [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt)
- older phone LPDDR4X at about 34 GB/s: ceiling 29.3 tok/s [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt)

The measured 19.6 tok/s is 29 percent of the 66.5 tok/s ceiling: same decade, right order of magnitude. The utilization is computed in the trace; the order-of-magnitude judgment is ours, stated in the trace text rather than computed by it [trace](../traces/lab09/02-phone-ledger-paper-exercise.txt).

Phone utilization is well below the 75 percent we measured on this Mac's Q4 baseline in Lab 07 [trace](../traces/lab07/02-ledger-predicted-vs-measured.txt).
That gap is plausible for a phone's OpenCL path versus a first-party GPU driver, but the point of the lab holds: the same one-line model from Lab 07 transfers across the device boundary without modification.
That satisfies the order-of-magnitude half of the verify gate. The gate as written names the whitepaper's iPhone rows, which our public source does not carry, so we treat the gate as adapted to the Samsung row rather than satisfied as written.

For step 5, the energy candor point, the model card itself carries the admission the lab asks you to notice.
Its limitations section says "Mobile power measurement is estimated rather than hardware-metered" [trace](../traces/lab09/01-fetch-model-card.txt).
We did not have to read between any lines; the vendor states the boundary of its own claim, and being able to quote that sentence is the lab's step 5 in practice.

## Footguns

- **The paper-exercise path cites tables a reader may not have.**
  The lab points the paper exercise at whitepaper Tables 3, 11, and 12 and Appendix D.2, but a reader without the whitepaper PDF cannot check those references.
  The public model card carries enough of the same material to do the exercise: the phone row with its tg128 number, the dash in the FP16 column, and the estimated-power admission are all in it [trace](../traces/lab09/01-fetch-model-card.txt).
  We used the model card as our source and cite it for every number above.
  If you are in the same position, fetch the model card README first.

## Traces

- [01-fetch-model-card.txt](../traces/lab09/01-fetch-model-card.txt): the vendor model card, including the S25 Ultra row (tg128 19.6, pp512 30.4, FP16 column a dash) and the estimated-power limitation
- [02-phone-ledger-paper-exercise.txt](../traces/lab09/02-phone-ledger-paper-exercise.txt): ledger ceilings at 77 and 34 GB/s, 29 percent utilization, the order-of-magnitude comparison, and the fit argument in bytes
