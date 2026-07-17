# Self assessment

## What this file is

This file is the ledger of what you can now do. It pairs with [LEARNING-PLAN.md](LEARNING-PLAN.md), which is the schedule, and with [measurements.md](dogfood/measurements.md), which is the ledger of the numbers you produced. That file records what you measured. This file records what you can now do and explain, using those numbers as evidence.

Touch this file at the end of every lab. For each lab, write down whether you met the can-do statement, what evidence you have, e.g. a specific measurement or a specific explanation you can now give, and what you would still need to do to close any remaining gap. Do not wait until the end of the week to fill it in. An entry written the same day the lab happened is worth more than a reconstructed entry written later.

This file is consumed by Labs 10 to 12. Lab 10 asks you to defend every whitepaper claim using a row from your own measurements, and this file is where you track whether you can. Lab 11, the capstone, draws on the can-do statements here to decide what the demo needs to show. Lab 12 asks you to teach the material back and score your own growth, and it does that by comparing your final explanations against the baseline entry below, point by point, on the rubric.

If you are forking this course for yourself, fork this file along with `LEARNING-PLAN.md`. Clear the filled-in answers, keep the templates, and start your own ledger.

## The say it out loud rubric

State this once here, and reference it from every entry below rather than restating it. An explanation passes the rubric when it does all four of the following.

1. It states the mechanism. It names the actual thing that causes the result, not just the result.
2. It uses your own measured number, not a number copied from the course text or from a vendor's page.
3. It names one limit honestly. Every explanation has a place where it stops being exactly true, and a good explanation says where that place is instead of hiding it.
4. It survives the follow up question printed in the lab. If the lesson gives you a specific question to expect next, your explanation should still hold up after that question is asked.

## The self-rating scale

Use this same four point scale for every can-do statement in this file.

- 1. Cannot do.
- 2. Can do with the page open.
- 3. Can do with my notes, without the page open.
- 4. Fluent and out loud, without notes.

## The baseline entry (write this before you touch any lab)

Before you read any lab content, write two five sentence explanations of what you already believe about how a language model runs on a device. Write them cold, from what you already know today, not from anything in this course. Do not edit them later. Lab 12 compares your final explanations against these two, point by point, on the rubric above.

**Explanation for a skeptical machine learning researcher, five sentences, written cold:**

1. ...
2. ...
3. ...
4. ...
5. ...

**Explanation for a non-technical executive, e.g. a hospital chief technology officer deciding whether to deploy this model on a device, five sentences, written cold:**

1. ...
2. ...
3. ...
4. ...
5. ...

Date written: ...

## Lab entries

Each entry below has the same shape: a can-do statement drawn from the course's lesson-level objectives, a worked-example delta prompt, an extension rep, a misconception check, a capstone thread line, and a self-rating using the scale above. For Labs 01, 03, 04, and 07, the worked-example delta prompt and the extension rep are prescriptive. They come from the project's own worked run and should be treated as given, not invented by the learner. For the other labs, the templates below carry blanks for you to fill from your own run.

### Orientation and primer

Can-do: state the one sentence the course hangs off of from memory, and hold enough bridge vocabulary from the primer to follow the labs.

Worked-example delta prompt: state the one sentence, that every generated token streams the entire weight file through the memory bus, and say in your own words what each term means for your own machine.

Extension rep: record your primer self-test answers here, question by question, or record your decision to skip the primer and why that decision was right for your own background.

Misconception check: before [ ] / after [ ], "the primer is required reading for everyone." State in one sentence who can skip it and how you decided whether that was you.

Capstone thread line: the one sentence you state here is the same sentence your capstone demo has to make true, live, on your own machine.

Self-rating (1 to 4): ...

### Lab 00, Prerequisites

Can-do: stand up a machine you have actually measured (rubric _/4). Criterion: record three baseline numbers plus your bandwidth spec, with both ledger files created.

Worked-example delta prompt: compare your machine's memory bandwidth spec against the reference run's 273 GB/s figure for an Apple M4 Pro. State in one sentence whether your ceiling number would be higher or lower, and why.

Extension rep: look up the bandwidth spec for a second machine you own or know, e.g. a phone, an older laptop, or a work machine. Record its bandwidth number next to your primary machine's number.

Misconception check: before [ ] / after [ ], "a faster chip means a faster model." State in one sentence what actually sets the ceiling instead.

Capstone thread line: your bandwidth spec and baseline decode number are the first two rows your capstone demo will need to display.

Self-rating (1 to 4): ...

### Lab 01, The Tokenizer

Can-do: encode and decode text by hand, and predict how a string will fragment before you run it (rubric _/4). Criterion: round trip every test string back to itself exactly, and for three strings you choose, guess fragment versus whole before running, getting two of three right.

Worked-example delta prompt: the reference run found that the course's own worked tokenization examples were wrong, e.g. one word the course claims fragments into three tokens actually fragments into five. Your own run will very likely disagree with the course text too, in the same direction or a different one. Write one sentence explaining why the lesson still holds even when its own worked example was wrong. The reason is that rare strings fragment more than common ones, regardless of the exact count.

Extension rep: tokenize your own product's real prompt template, or any real prompt you already send to a model. Record the token count. Later, once you have done Lab 04, compute what that prompt costs at prefill and what one generated reply costs at decode.

Misconception check: before [ ] / after [ ], "the model sees words." State in one sentence what the model actually sees instead.

Capstone thread line: your vocabulary size and your own fragmentation examples feed the token stream surface in the Lab 11 capstone demo.

Self-rating (1 to 4): ...

### Lab 02, The Forward Pass

Can-do: run one forward pass and read its shape (rubric _/4). Criterion: locate every value from the lesson's spec table inside your own program's output, and count the attention heads from tensor shapes yourself, rather than reading the count off a chart.

Worked-example delta prompt: state, in your own program's output, the shape of the logits tensor for a short prompt, and the query and key or value head counts you counted from the projection shapes. Compare against the reference run's shapes and note whether the model you ran uses the same head arrangement.

Extension rep: head count a different open model's config file, one you have not run in this course, e.g. a config file you can find on Hugging Face. State its query heads and key or value heads, and whether it uses grouped query attention, meaning an arrangement where several query heads share one key or value head to save cache memory.

Misconception check: before [ ] / after [ ], "the head counts are a fixed property of every transformer." State in one sentence why they vary model to model.

Capstone thread line: your counted head numbers are the numbers your capstone demo will use if it shows attention shape.

Self-rating (1 to 4): ...

### Lab 03, The KV Cache

Can-do: price the memory of any transformer's cache from its config alone, and defend why generation without it is unusable (rubric _/4). Criterion: apply your formula to a model you have never run and land within 5 percent of a published figure, and state the cached versus cacheless slowdown you measured yourself.

Worked-example delta prompt: the reference run's own arithmetic gave 9.66 GB for the cache at 65,536 tokens of context, where the course text states a smaller figure. The reference run's own llama.cpp allocation, at 9216 MiB, confirmed the hand calculation, not the course text. Do your own hand calculation for this same context length, on your own model's configuration numbers, and state which number you trust and why. That choice, trusting your own reproducible arithmetic over the printed course text, is what it means to check a vendor's claim against primary evidence rather than accept it.

Extension rep: re-price the cache for Llama-3-70B, using 80 layers, 8 key or value heads, and a head dimension of 128, at 8,000 tokens of context. Then answer, in one sentence, why a model roughly nine times larger than Bonsai has a cache only about 2.2 times larger per token. The answer is that cache size scales with the number of layers times key or value heads times head dimension, not with the model's total parameter count.

Misconception check: before [ ] / after [ ], "memory pressure comes from the weights." State in one sentence where else memory pressure comes from, using your own cached versus cacheless numbers. The reference run measured 97.3 tokens per second cached against 4.9 tokens per second without a cache.

Capstone thread line: your cache bytes per token, and your own measured growth trace, feed the KV cache gauge in the Lab 11 capstone demo.

Self-rating (1 to 4): ...

### Lab 04, Prefill versus Decode

Can-do: attribute a throughput number to its phase and its bottleneck (rubric _/4). Criterion: given any triple of model bytes, bandwidth, and phase, say whether it is compute bound or bandwidth bound, and predict the direction a speedup will move when weights shrink. Your own bench should show decode speedup several times larger than prefill speedup.

Worked-example delta prompt: restate the shape of the course's own bandwidth argument, but in your own numbers. Fill in the form: my decode moved from my baseline number to my 1-bit number because the model's bytes fell by my own measured ratio, and my prefill moved by a much smaller amount because each byte was already shared across many tokens during that phase. If you cannot make this comparison against an FP16 baseline because it did not fit on your machine, use the byte ratio you can compute against whichever baseline you do have, and say so plainly. The reference run's own baseline was a 4-bit model, not FP16, for exactly this reason, and its measured decode speedup was 2.29 times that baseline, not the 5 to 8 times figure the vendor's whitepaper reports against its own FP16 comparison.

Extension rep: predict a smaller model's decode speed from its file size before you benchmark it, then run the benchmark and check your prediction. Write your predicted number down before you look at the measured number.

Misconception check: before [ ] / after [ ], "a faster model is faster everywhere." State in one sentence why the same model can be much faster at decode and barely faster at prefill.

Capstone thread line: your prefill and decode numbers feed the phase bar in the Lab 11 capstone demo.

Self-rating (1 to 4): ...

### Lab 05, Weights on Disk

Can-do: parse the quantized weight format from raw bytes alone (rubric _/4). Criterion: your reconstruction matches the runtime's own values exactly, and your predicted file size matches the actual file size within the format's known container overhead.

Worked-example delta prompt: state your own computed bits per weight for the format you parsed, and compare it against the reference run's 1.125 bits per weight figure. If your format differs, state your own number and where the extra bits go.

Extension rep: parse one Q4_0 block by hand, using the same byte level method this lab taught for the 1-bit format. State its scale value and its packed values, and confirm your reconstruction against the runtime's own dequantized values for that block.

Misconception check: before [ ] / after [ ], "a quantized file stores the model at full precision and shrinks it on load." State in one sentence what the file actually stores instead.

Capstone thread line: your byte level reconstruction is the evidence Lab 10 needs to mark the weight format claim as reproduced, not just quoted from the vendor.

Self-rating (1 to 4): ...

### Lab 06, Reading the Kernel

Can-do: read an unfamiliar GPU kernel for what it does with memory (rubric _/4). Criterion: answer the lesson's five questions, and state where the format gets unpacked and what value never gets fully expanded in memory.

Worked-example delta prompt: state, in your own words, the specific line or lines in the kernel where the packed format gets unpacked, and confirm that the kernel never materializes a full precision copy of the weights in memory. Compare this against the reference run's own citation of the exact lines where this happens.

Extension rep: name one place where a Q4_0 kernel would have to differ from the 1-bit kernel you just read, given that Q4_0 packs a different number of values per group. You do not need to write the kernel, only name the specific difference.

Misconception check: before [ ] / after [ ], "the GPU converts everything back to full precision before doing math on it." State in one sentence what the kernel does instead.

Capstone thread line: your kernel reading gives Lab 10 the evidence to confirm, from source, that no full precision materialization happens in the hot path.

Self-rating (1 to 4): ...

### Lab 07, The Bandwidth Ledger

Can-do: turn a spec sheet into a throughput prediction and defend the gap between prediction and measurement (rubric _/4). Criterion: your ceiling lands within two times your measured number, and you can name the specific cause of the gap, e.g. utilization, using your own utilization percentages.

Worked-example delta prompt: the reference run's own verify gate passed only under a generous reading. Its byte ratio predicted a 4.34 times speedup, and its measured speedup was 2.29 times. Score your own gate with the same honesty rather than rounding the gap away. Naming that gap honestly is the rubric's third point in practice, naming one limit honestly. Also compute your own energy figure using the same formula the reference run used. Applying that formula to the vendor's public model card, rather than to a direct hardware measurement, gave an implied 27.8 watts for the 1-bit model against an implied 27.1 watts for FP16 on the same chip, showing that the energy advantage comes from speed, not from a lower power draw.

Extension rep: price a machine you do not own, e.g. a friend's laptop or a much faster desktop GPU. Predict the model's decode ceiling on that machine, and state which phase, prefill or decode, would change the most and which would barely change.

Misconception check: before [ ] / after [ ], "the speedup equals the compression ratio." State in one sentence, using your own utilization numbers, why it does not.

Capstone thread line: both of your ceiling numbers and both of your utilization numbers feed the bandwidth ledger gauge in the Lab 11 capstone demo.

Self-rating (1 to 4): ...

### Lab 08, Quantize a Layer Yourself

Can-do: quantize a layer yourself and see it fail (rubric _/4). Criterion: report your own reconstruction error numbers, plus one sentence on what a real quantization method has to add beyond what you just did.

Worked-example delta prompt: state your own mean squared error, meaning the average squared gap between the original weights and your reconstructed weights, and your own cosine similarity, meaning a measure of how closely two rows of numbers point in the same direction, for the layer you quantized. Also state your own perplexity, meaning a score of how well the model predicts held out text, where lower is better, before and after quantization. Compare against the reference run's own numbers, where naive quantization moved perplexity from 4.55 on coherent text to a number in the millions, producing text with no coherence at all.

Extension rep: before running it, predict whether a different scale rule, e.g. using the maximum absolute value instead of the mean absolute value, will make the reconstruction error larger or smaller. Then run it and check your prediction.

Misconception check: before [ ] / after [ ], "quantizing weights to one bit is basically the same as quantizing to four bits, just more of it." State in one sentence why the naive one-bit result differs in kind, not just in degree.

Capstone thread line: your own reconstruction error numbers are the evidence Lab 10 needs to confirm that naive one-bit quantization destroys quality, and that a real method must do something more.

Self-rating (1 to 4): ...

### Lab 09, Cross-Device

Can-do: re-price the model for a phone (rubric _/4). Criterion: compute the phone's ceiling yourself, place the vendor's measured number inside that ceiling, and quote one caveat from the vendor's own footnotes.

Worked-example delta prompt: state your own computed ceiling for the device class you priced, and where the vendor's own measured number falls relative to that ceiling. Compare against the reference run's own figures, where a phone-class device at roughly 77 GB/s gave a ceiling of 66.5 tokens per second, and the vendor's own measured number landed at about 29 percent of that ceiling, in the same order of magnitude.

Extension rep: re-price the model for a tablet-class device at roughly 34 GB/s of bandwidth. State the resulting ceiling and compare it against the phone-class ceiling above.

Misconception check: before [ ] / after [ ], "a smaller model always runs fine on a small device." State in one sentence what actually decides whether the model runs there, using the vendor's own footnote about FP16 not fitting at all on that device class.

Capstone thread line: your phone-class and tablet-class ceilings are the numbers Lab 10 needs to confirm the vendor's claim that fit is the feature on small devices.

Self-rating (1 to 4): ...

### Lab 10, Smoke Test

Can-do: defend every whitepaper claim in your own words (rubric _/4). Criterion: answer all seven questions inside their time limits, each one citing a row from your own measurements.md.

Worked-example delta prompt: for every claim in the vendor's whitepaper, state whether you reproduced it, reproduced its shape but not its exact number, or could only confirm it on paper without hardware. Cite the specific row in your own measurements file for each one. This lab has no extension rep. It is the audit itself, where every other lab's evidence gets checked against the vendor's claims in one place.

Misconception check: before [ ] / after [ ], "a whitepaper's numbers are the numbers I should quote." State in one sentence why you quote your own measured row instead, and label the vendor's own figure separately when you cite it.

Capstone thread line: this table is the source Lab 11's capstone demo pulls every displayed number from.

Self-rating (1 to 4): ...

### Lab 11, Capstone, Glass-Box Inference

Can-do: ship a working glass-box demo (rubric _/4). Criterion: a stranger can run your demo with one command, and every number the demo displays traces back to a row in your own ledger.

Worked-example delta prompt: state which of your own measured numbers, e.g. time to first token, inter-token latency, or cache size, actually appear live in your demo, and confirm each one traces back to a specific row in your own measurements file.

Extension rep: name one gauge you would add to the demo beyond the ones you built, e.g. a live view of bandwidth utilization or a live view of quantization error, and what row in your ledger would feed it.

Misconception check: before [ ] / after [ ], "a demo only needs to look convincing." State in one sentence why every number in this demo has to trace back to a measurement instead.

Capstone thread line: this is the capstone. Every thread line from the earlier entries in this file should point here.

Self-rating (1 to 4): ...

### Lab 12, Cleanup, Teach It Back

Can-do: teach the material back and measure your own growth (rubric _/4). Criterion: when you score your explanations against the rubric, they beat the cold answers you gave in the baseline entry, on all four points of the rubric.

Worked-example delta prompt: this is the baseline comparison. Write your final two explanations, one for a skeptical machine learning researcher and one for a non-technical executive, e.g. a hospital chief technology officer deciding whether to deploy this model on a device, using the same two-audience test described in `LEARNING-PLAN.md`. Then compare each final explanation against your baseline entry above, point by point, on the say it out loud rubric. State, for each of the four rubric points, whether your final explanation now passes it and whether your baseline explanation did.

Extension rep: none beyond the comparison itself. The comparison against your own cold baseline is the exercise this lab asks for.

Misconception check: before [ ] / after [ ], "explaining something well once means you now understand it." State in one sentence what the four point rubric checks for that a single good explanation does not prove.

Capstone thread line: this entry closes the loop the baseline entry opened. Both entries together are the evidence that this week changed what you can do, not just what you read.

Self-rating (1 to 4): ...

## Off-course entries

These four entries cover the units in `LEARNING-PLAN.md` that no lab in this course teaches. They follow the same shape as the lab entries above, a can-do statement and a self-check question, since there is no lab walkthrough or measured number to attach an extension rep or a worked-example delta to.

### Off-course, Ternary Quantization

Can-do: explain why a ternary weight needs about 1.58 bits rather than exactly 1 bit, and what a ternary model can represent that a binary model cannot.

Self-check question: without looking it up, can you state why storing a weight with three possible values, minus one, zero, or plus one, takes more than one bit, and why the ability to represent an exact zero weight matters for what the model can express?

Self-rating (1 to 4): ...

### Off-course, State-Space Models, Including Mamba

Can-do: explain, to someone who already understands the KV cache from Lab 03, why a state-space model's memory cost does not grow with sequence length the way a transformer's KV cache does, and what it gives up to get that property.

Self-check question: can you state, in your own words, what a state-space model keeps instead of a full history of past tokens, and why that choice trades exact recall of earlier tokens for flat memory cost as the sequence grows?

Self-rating (1 to 4): ...

### Off-course, Hardware Classes Beyond Apple Silicon

Can-do: explain, at a conceptual level, how a GPU organizes memory into a hierarchy of caches and how a TPU differs from a GPU in memory layout, the way Lab 06 explained Apple's Metal kernel.

Self-check question: can you say, in plain terms, one way a GPU's cache hierarchy differs from a TPU's, and why getting memory alignment wrong costs you speed on either one?

Self-rating (1 to 4): ...

### Off-course, Feature Stores and Caches in the ML Ecosystem

Can-do: describe what a feature store does and name a caching trade-off from the wider machine learning operations stack that also applies to caching model predictions.

Self-check question: can you describe what a feature store does, in one sentence, and name one caching trade-off from your own past infrastructure work that also applies to caching model predictions?

Self-rating (1 to 4): ...
