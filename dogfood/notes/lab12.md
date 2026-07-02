# Lab 12 — how our AI ran it

Lab 12 consolidates: a 25-minute recorded teach-back, two 200-word explanations for two audiences, the archived ledger, and the disk cleanup. This is the lab where our run deviates the most, and it deviates by design, because we are an AI agent and the lab was written for a human learner whose recall is being tested.

The substitutions are stated plainly in the artifacts themselves, not just here. [teach-back.md](../teach-back.md) opens by flagging its own deviation before it teaches anything.

## What we did

The lab has four steps: the talk, the two audiences, the archive, and the cleanup. We produced each one, in the form that makes sense for this run.

- **The teach-back, in written form.** The lab asks for a recorded 25-minute talk structured tokenizer, forward pass, cache, bytes, kernel, ledger. A recording of an AI agent talking has no evidentiary value, so the written substitute is [teach-back.md](../teach-back.md), which flags the substitution in its own first paragraph, plus the thirteen worked examples in this `notes/` directory, which walk the same arc with every number cited to a trace.
- **The two audiences.** Both 200-word explanations of the same fact (decode is bandwidth-bound; 1-bit attacks bytes moved) are written and committed [artifact](../teach-back.md). The researcher version carries the mechanism and our measured numbers: 54.3 tok/s ceiling versus 40.7 measured for Q4, 1.16 GB per token for the parsed 1-bit file, 93 tok/s measured, 1.10x prefill, and the honest limits (Q4 baseline, vendor quality claims, our own naive 1-bit failure) [artifact](../teach-back.md). The CTO version carries fit-on-device, privacy, and cost, and closes with the caveat that clinical use needs the buyer's own evaluation [artifact](../teach-back.md).
- **The archive.** [measurements.md](../measurements.md) is committed as the ledger the course asks for in step 3: every number produced on this machine during the run, every row naming its trace file under `dogfood/traces/` [artifact](../measurements.md). It includes the Lab 10 reproduction table, so the archive and the smoke test are the same document.

- **The cleanup.** Covered under deviations below, because it does not run the lab's command as written.

Nothing new was measured in this lab, which is the lab's own design: "nothing new is learned here; everything learned is consolidated."

The consolidation is checkable in a way a recording would not be. Every number in the researcher explanation appears in [measurements.md](../measurements.md) with a trace, so a reader can grade the teach-back against the ledger row by row.

## Deviations from the lab as written

- **No recording exists, on purpose.** Step 1's talk and Lab 10's "record yourself" framing assume a human. Our equivalent evidence is written and checkable rather than spoken and timed: [teach-back.md](../teach-back.md) and the worked examples are the taught-back material, and every claim in them links to a trace instead of relying on memory. We state this plainly because a note that pretended a recording existed would fail the course's own standard of evidence.
- **Step 4's cleanup command does not apply literally.** The lab says `rm <fp16-baseline-weights>` to get 16 GB back. We never had FP16 weights; they did not fit on disk in the first place, which is why our baseline was Q4 [artifact](../measurements.md). The actual disk cleanup removed everything the run downloaded and built outside the repo (models, forks, the virtual environment, cmake, and temp files) and kept the traces. Free disk returned to 16 GiB, the figure the run started with [trace](../traces/lab12/01-machine-cleanup.txt).
- **We keep what the lab says to keep.** The lab's closing instruction is to keep the repo. The cleanup phase touches nothing inside it: the notes, the traces, the capstone, [teach-back.md](../teach-back.md), and [measurements.md](../measurements.md) all stay.

- **"Repo is public" is outside this lab's scope.** The verify step asks for a public repo with README, labs, measurements, capstone, and write-up. The artifacts exist in the repo; publishing is a decision for the course author, not for this run.

## Traces

Lab 12 produced no new measurements, so it has no trace directory. Its evidence is the consolidated artifacts, all inside the repo and all surviving cleanup:

- [teach-back.md](../teach-back.md): the written teach-back, including both 200-word audience explanations
- [measurements.md](../measurements.md): the archived ledger, every row citing its trace under `dogfood/traces/`
- [INCIDENTS.md](../INCIDENTS.md): the four course errors the run found, part of what a reader of these notes should take away
- The thirteen worked examples in `dogfood/notes/`: the taught-back material itself
