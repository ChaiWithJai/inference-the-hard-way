# Learning plan

## What this file is

This file is a one week learning plan for running this tutorial. It came out of a calibration conversation with a model-lab founder, meaning a conversation whose purpose was to find out what the plan's author already knows and where the gaps are. The founder's lab builds 1-bit and ternary language models for inference. The founder reviewed the author's knowledge and gave a direct verdict, a syllabus, and a one week time box. This file turns that syllabus into a day by day schedule against the labs in this repository, plus the off-course material the syllabus asks for that no lab in this repository teaches.

This file pairs with [SELF-ASSESSMENT.md](SELF-ASSESSMENT.md). This file is the schedule. The other file is the ledger where you record, day by day, whether you actually met each objective, with evidence.

This plan is written for an application engineer. That means someone who ships AI products and already knows how to build the app around a model's API. The founder said directly that this layer is fine and needs no work. What the founder said needed work is the layer below the API: how the model works, how the inference infrastructure works, and the algorithms that move bytes from a file on disk to a token on the screen. The founder called this knowledge superficial, not absent, and gave one week to deepen it. If you are reading this to fork it for yourself, you are most likely in the same position: you can build the app, and you now need to understand what is happening underneath it.

## The verdict, stated plainly

The founder said that the plan's author was good at the app level, understood the ecosystem, and knew how to take things apart and talk to people, but was not well versed in the lower-level stuff, meaning how the model works, how the infrastructure works, and the algorithms. The founder also said the gap is shallow, not a total absence of knowledge, and guessed that the author's knowledge was superficial in places and needed deepening in those areas.

This plan treats that verdict as the starting point. The app and ecosystem layer needs no remediation. The model, infrastructure, and algorithm layer needs a week of deliberate study, and this file is that week.

## What the model lab actually does

Before the schedule, three corrections from that conversation, so this plan does not carry forward a wrong model of what the founder's lab does:

- The lab does not optimize training. The founder said that the lab does not optimize training and instead optimizes inference only, making an already trained model much more efficient without retraining it from scratch. The lab's focus is inference, plus fine-tuning or distilling an already trained model to make it efficient.
- Edge devices are where the lab started, not what the technology is limited to. The founder said edge was chosen because it is cheaper to run and easier to show latency and power gains on a small model, and that the underlying method applies to any model, including a large model like GPT-5.
- The lab is exploring a platform where a customer brings their own model and their own data, and the lab's technology makes that model small and efficient without the lab seeing the customer's data. The customers the founder named are application engineers embedding AI into products, e.g. the many teams at a company like Uber building AI features, not only the lab itself.

The lab builds both binary models, where each weight is one of two values, and ternary models, where each weight is one of three values. This course, as built, teaches the binary case only. Day 6 of this plan adds a short unit on the ternary case, since the lab treats both as core to what it builds.

## The one week schedule

Each day names the objective it serves, using the labels from the objective hierarchy in the next section (C1 through C4), the reading you do before you act, and the self-assessment gate you record in `SELF-ASSESSMENT.md` at the end of the day. The reader groups referenced below are: Start Here, Primer (optional), Setup (Lab 00), The Moving Parts (Labs 01 to 04), The Bytes (Labs 05 to 08), and Prove It (Labs 09 to 12).

### Day 1: Orientation, the primer, and setup

- Objectives served: C3 (trace the pipeline from checkpoint to running model), C1 (predict throughput from spec sheets).
- Reading: [docs/orientation.md](docs/orientation.md) for the one sentence the tutorial hangs off of. Then the five part primer: [Primer 00](docs/primer/00-using-this-primer.md) through [Primer 04](docs/primer/04-from-checkpoint-to-running-model.md). The primer covers, in order: how to use the primer, why the course is shaped as it is, where a model comes from, the anatomy of a transformer, and the five stages between a checkpoint and a running model. Each primer section takes five to eight minutes.
- Then do [Lab 00, Prerequisites](docs/00-prerequisites.md): inventory your machine, pull the model files, and record your first baseline numbers.
- A caveat on runtime environments: Primer 04 names the runtime as one of the five pipeline stages, and the course works in two runtimes, llama.cpp and MLX, both on Apple silicon, but no lab compares runtime environments directly, so other runtimes such as vLLM or ONNX Runtime stay out of scope here, and if you need them, add a short reading slot on Day 6 using each runtime's own documentation.
- Self-assessment gate: record in `SELF-ASSESSMENT.md` whether you can state the one sentence from the orientation from memory, whether you passed the primer's three question self-test, and whether your machine's bandwidth and baseline decode speed are both recorded in `measurements.md`.

### Day 2: The tokenizer and the forward pass

- Objectives served: C1, C3.
- Reading and labs: [Lab 01, The Tokenizer](docs/01-tokenizer.md), then [Lab 02, The Forward Pass](docs/02-forward-pass.md).
- Self-assessment gate: record whether you can locate every value in Lab 02's spec table inside your own program output, and whether you counted the query and key/value attention heads yourself from the tensor shapes rather than reading them off a chart.

### Day 3: The KV cache, the center of this week, and prefill versus decode

- Objectives served: C1, C3. This is the topic the founder singled out by name. The founder said that understanding the KV cache and why it matters is extremely important to the lab, one of the things the lab cares about most. Treat this lab as the center of the week, not one topic among many.
- Reading and lab: [Lab 03, The KV Cache](docs/03-kv-cache.md). Price the cache by hand and watch it grow token by token, as the lab asks.
- Then [Lab 04, Prefill versus Decode](docs/04-prefill-vs-decode.md), which shows why the two phases of inference obey different physics.
- Self-assessment gate: record your own cache size calculation at 65,536 tokens of context. On this machine, that number came out to 9.66 GB. The course text states a smaller figure for this same calculation, so if your own arithmetic gives a different number than the course text, trust your own arithmetic and record it, with the course text's number noted as a known discrepancy. Also record your measured decode speedup for the 1-bit model over your baseline. On this machine, that measured speedup was 2.29 times the baseline's decode speed. The course text also cites a vendor figure of 5 to 8 times, taken from the whitepaper's own comparison against an FP16 baseline. Label that 5 to 8 times figure as the vendor's FP16 comparison whenever you cite it, since your own measured baseline may not be FP16, e.g. this machine's baseline was 4-bit because the FP16 model did not fit in memory. Also complete the two-audience test from "The two-audience test" below: explain the KV cache once for the skeptical machine learning researcher and once for the hospital chief technology officer, and record both explanations in `SELF-ASSESSMENT.md`.

### Day 4: Weights on disk and the kernel

- Objectives served: C1, C2.
- Reading and labs: [Lab 05, Weights on Disk](docs/05-weights-on-disk.md), then [Lab 06, Reading the Kernel](docs/06-reading-the-kernel.md).
- Self-assessment gate: record whether your byte-level reconstruction of the weight format matched the runtime's own values exactly, and whether you can answer, in your own words, what the kernel never materializes in memory and why that matters for bandwidth.

### Day 5: The bandwidth ledger and quantizing a layer yourself

- Objectives served: C1, C2.
- Reading and labs: [Lab 07, The Bandwidth Ledger](docs/07-bandwidth-ledger.md), then [Lab 08, Quantize a Layer Yourself](docs/08-quantize-a-layer.md).
- Self-assessment gate: record whether your predicted decode speed, from dividing memory bandwidth by model bytes, landed within two times your measured decode speed. Record your own quantization error numbers from Lab 08 and one sentence on what a real quantization method must add beyond the naive approach you just tried.

### Day 6: Cross-device, the smoke test, and the four off-course units

- Objectives served: C2, C4, plus the four gap units below.
- Reading and labs: [Lab 09, Cross-Device](docs/09-cross-device.md), then [Lab 10, Smoke Test](docs/10-smoke-test.md), which asks you to reproduce every reproducible claim in the whitepaper and defend it out loud.
- Then do the four off-course units below, each inside its own time box. See "Off-course units" for the full content of each.
- Self-assessment gate: record whether your Lab 10 table is complete with every claim tied to your own measurement, and answer the self-check question at the end of each of the four off-course units, recording each answer in its matching entry in `SELF-ASSESSMENT.md`. Also complete the two-audience test: explain fit versus speed on a phone once for the skeptical machine learning researcher and once for the hospital chief technology officer.

### Day 7: The capstone and teaching it back

- Objectives served: C4.
- Reading and labs: [Lab 11, Capstone: Glass-Box Inference](docs/11-capstone-glass-box.md), then [Lab 12, Cleanup: Teach It Back](docs/12-cleanup-teach-back.md).
- Self-assessment gate: record whether a stranger can run your capstone demo with one command, and complete the two-audience test described below, comparing your answers today against the cold, unprepared answers you would have given on Day 1.

## The objective hierarchy

This is the objective hierarchy this course is built against, reproduced here so the schedule above points at named targets rather than vague topics.

### Course-level objectives

| ID | Objective | Depth of understanding expected | How you know you have met it |
|---|---|---|---|
| C1 | Predict the decode and prefill throughput of any open-weights model on any hardware, from spec sheets and file sizes alone, and explain any gap between your prediction and what you measure. | Analyze: you can work out why a number came out the way it did. | Your prediction lands within two times the measured number, and you can name the specific cause of any gap, e.g. utilization, cache reads, or which baseline you compared against. |
| C2 | Check a vendor's efficiency claims against primary evidence: parse the weight format yourself byte by byte, read the kernel that consumes those bytes, and reproduce the shape of the vendor's own benchmark. | Evaluate: you can judge whether a claim holds up. | Every row in your Lab 10 table cites either your own measurement or your own calculation, and any claim you could not verify yourself is labeled as the vendor's claim. |
| C3 | Trace the inference pipeline, from checkpoint, to file format, to runtime, to kernel, to the physical chip, and locate any performance or memory problem within that chain. | Analyze: you can place a symptom in the right stage. | Given a symptom, e.g. slow decode, an out of memory error at long context, or a phone that will not load the model, you can name the stage responsible and the number from your own measurements that proves it. |
| C4 | Explain the layer below the API to a skeptical machine learning researcher and to a non-technical executive, without changing the underlying facts between the two conversations, and ship a working artifact that shows those internals live. | Create: you can produce a new artifact and a new explanation, not just recall the material. | Both of your 200 word explanations pass the four point rubric in Lab 12, and a stranger can run your capstone demo with a single command. |

### Module-level objectives

| Reader group | Objective | Serves which course objectives | How you know you passed the gate |
|---|---|---|---|
| Start Here | State the one sentence the course hangs off of, that every generated token streams the entire weight file through the memory bus, and map which lab supplies each part of that sentence. | C1, C3 | You can reproduce the lab map from memory, without looking it up. |
| Primer (optional) | Hold enough bridge vocabulary to follow the labs: what a checkpoint is, what a transformer block contains, the five pipeline stages, and why this course covers inference only. | C3 | You pass the primer's three question self-test. |
| Setup (Lab 00) | Set up a machine you have actually measured: your bandwidth spec recorded, your baseline throughput measured, and both ledger files created. | C1, C2 | `measurements.md` and `SELF-ASSESSMENT.md` both exist and both have their first entries filled in. |
| The Moving Parts (Labs 01 to 04) | Explain and measure the runtime path: what a token costs, what one forward pass does, why the cache exists and how much it weighs, and why prefill and decode hit different bottlenecks. | C1, C3 | You reproduce the prefill versus decode asymmetry on your own hardware, and you price the cache by hand rather than by looking up a formula's answer. |
| The Bytes (Labs 05 to 08) | Verify the storage path end to end: decode the 1-bit format from raw bytes, confirm the kernel never expands those bytes back to full precision in memory, predict speed from byte counts, and see for yourself why naive 1-bit quantization fails. | C1, C2 | Your byte-level reconstruction matches the reference implementation exactly, and your bandwidth prediction lands within two times the measured number. |
| Prove It (Labs 09 to 12) | Move the model across a device boundary, reproduce every reproducible whitepaper claim in your own words, ship the glass-box demo, and teach the material back to both audiences. | C2, C4 | Your Lab 10 table is complete, your capstone runs, and both of your explanations pass the rubric, scored against your own cold answers from Lab 00. |

### Lesson-level objectives

Each row below states what the lesson asks you to be able to do, and the specific criterion that tells you whether you did it.

| Lesson | Outcome | Criterion |
|---|---|---|
| Orientation | State the one sentence the course hangs off of and the division behind it. | Recite that ceiling equals bandwidth divided by bytes, and say in your own words what each term means for your own machine. |
| Primer 00 | Decide correctly whether you need the primer. | Answer the primer's self-test, or if you miss a question, know which primer section answers it. |
| Primer 01 | Explain why the course is shaped the way it is. | State, in one sentence each and without notes, why the course covers inference only, why it uses an extreme 1-bit model, and why it has two gates per lab. |
| Primer 02 | Distinguish a model's architecture from its weights, and training cost from inference cost. | Explain why the Bonsai model used in this course depends on a Qwen3 model that was already trained. |
| Primer 03 | Name the parts a token passes through inside a transformer, and derive why a KV cache has to exist. | Reproduce the 144 kilobyte per token cache size from the model's own configuration numbers, not from memory. |
| Primer 04 | Sort any inference symptom into one of the five pipeline stages. | Correctly sort the symptom table from the primer, without looking at the answer key first. |
| Lab 00 | Stand up a machine you have actually measured. | Record three baseline numbers plus your bandwidth spec, with both ledger files created. |
| Lab 01 | Encode and decode text by hand, and predict how a string will fragment before you run it. | Round trip every test string back to itself exactly, and for three strings you choose, guess fragment versus whole before running, getting two of three right. |
| Lab 02 | Run one forward pass and read its shape. | Locate every value from the lesson's spec table inside your own program's output, and count the attention heads from tensor shapes yourself. |
| Lab 03 | Price the memory of any transformer's cache from its config alone, and defend why generation without it is unusable. | Apply your formula to a model you have never run and land within 5 percent of a published figure, and state the cached versus cacheless slowdown you measured yourself. |
| Lab 04 | Attribute a throughput number to its phase and its bottleneck. | Given any triple of model bytes, bandwidth, and phase, say whether it is compute bound or bandwidth bound, and predict the direction a speedup will move when weights shrink. Your own bench should show decode speedup several times larger than prefill speedup. |
| Lab 05 | Parse the quantized weight format from raw bytes alone. | Your reconstruction matches the runtime's own values exactly, and your predicted file size matches the actual file size within the format's known container overhead. |
| Lab 06 | Read an unfamiliar GPU kernel for what it does with memory. | Answer the lesson's five questions, and state where the format gets unpacked and what value never gets fully expanded in memory. |
| Lab 07 | Turn a spec sheet into a throughput prediction and defend the gap between prediction and measurement. | Your ceiling lands within two times your measured number, and you can name the specific cause of the gap, e.g. utilization, using your own utilization percentages. |
| Lab 08 | Quantize a layer yourself and see it fail. | Report your own reconstruction error numbers, plus one sentence on what a real quantization method has to add beyond what you just did. |
| Lab 09 | Re-price the model for a phone. | Compute the phone's ceiling yourself, place the vendor's measured number inside that ceiling, and quote one caveat from the vendor's own footnotes. |
| Lab 10 | Defend every whitepaper claim in your own words. | Answer all seven questions inside their time limits, each one citing a row from your own `measurements.md`. |
| Lab 11 | Ship a working glass-box demo. | A stranger can run your demo with one command, and every number the demo displays traces back to a row in your own ledger. |
| Lab 12 | Teach the material back and measure your own growth. | When you score your explanations against the rubric, they beat the cold answers you gave on Day 1, on all four points of the rubric. |

## Off-course units

The founder's syllabus asks for four things that this course does not fully cover. This section names each one, explains why it is on the plan, gives it a time box, and gives you a self-check question. Do these on Day 6. The founder's time box was one to two hours per architecture, and that time box applies directly to the state-space models unit below, since that unit is an architecture. The ternary quantization unit below is a quantization scheme, not an architecture, but it shares the same one to two hour time box on Day 6, so this section calls both of them off-course study topics rather than architecture topics.

### Ternary quantization

Why this is on the plan: the founder described the lab's core technology as covering both binary models, where each weight is one of two values, and ternary models, where each weight is one of three values. This course, as built, only teaches the binary case, in Lab 08 and in the weight format labs. A plan meant to prepare you to talk about that technology cannot skip the ternary case or treat it as a minor footnote.

Content to cover in this slot: a ternary weight takes one of three values, minus one, zero, or plus one. Because there are three possible values instead of two, storing one ternary weight takes a little more than one bit. The usual figure quoted for this scheme is about 1.58 bits per weight, since that is the number of bits needed to distinguish three possible states rather than two. In practice, implementations often pack multiple ternary weights into a small group of bits rather than storing 1.58 bits per weight literally, e.g. packing five ternary weights into one byte. The practical difference from the binary case in this course is that a ternary weight can be exactly zero, which means a ternary model can represent "this connection contributes nothing" directly, while a binary model must always pick a nonzero direction for every weight. This changes both the model's size, since ternary needs somewhat more storage per weight than binary, and its behavior, since it can represent sparsity directly.

Time box: 30 to 45 minutes.

Self-check question: can you state, without looking it up, why a ternary weight needs about 1.58 bits rather than exactly 1 bit, and what a ternary model can represent that a binary model cannot?

### State-space models, including Mamba

Why this is on the plan: the founder named state-space models as one of two architectures worth one to two hours each, alongside the transformer architecture this course already teaches in depth through the primer and the labs. This course's primer touches state-space models in one paragraph, which is not enough to meet the founder's time box on its own.

Content to cover in this slot: read the abstract of the Mamba paper (Gu and Dao, "Mamba: Linear-Time Sequence Modeling with Selective State Spaces," 2023), plus one survey or explainer article on state-space models as an alternative to the transformer architecture. The core idea to take away is that a state-space model processes a sequence by keeping a running summary, called the state, that updates as each new token arrives, rather than attending back over every previous token the way a transformer does. This is why a state-space model's memory cost per token can stay flat as the sequence grows, while a transformer's memory cost grows because of the KV cache you priced in Lab 03. The trade-off is that a state-space model discards the exact history of earlier tokens once it folds them into the running state, while a transformer can, in principle, look back at any earlier token exactly.

Time box: one to two hours, matching the founder's stated cap for this architecture.

Self-check question: can you explain, to someone who understands the KV cache from Lab 03, why a state-space model's memory cost does not grow with sequence length the way a transformer's KV cache does, and what it gives up to get that property?

### High-level training loop

Why this is on the plan: the founder asked for a high-level understanding of how a model is trained, explicitly saying this does not require linear algebra, calculus, or probability. This is not a new unit. It is already covered by [Primer 02, Where a Model Comes From](docs/primer/02-where-models-come-from.md), whose own scope statement matches that request directly: "A model is a large array of numbers. Training wrote the array once, at a very large cost. Inference reads the array and never changes a value." Read Primer 02 on Day 1 if you have not already.

Time box: already included in Day 1's primer reading.

Self-check question: can you state, in one sentence, the difference between what happens to the model's numbers during training and what happens to them during inference?

### Hardware classes beyond Apple silicon

Why this is on the plan: the founder named GPUs and TPUs by name and asked specifically how each handles caching and alignment. This course is built and run on Apple silicon, and its kernel reading lab, Lab 06, and its cross-device lab, Lab 09, both stay inside the Apple hardware family. Neither lab teaches how a general GPU or a TPU handles caching or memory alignment, so this remains a real gap the course does not close on its own.

Content to cover in this slot: find one reading or video that explains, at a conceptual level, how a GPU organizes memory into a hierarchy of caches, e.g. registers, shared memory, and global memory, and why aligning memory accesses to that hierarchy affects speed. Then find one reading that explains, at the same conceptual level, how a TPU differs from a GPU, e.g. a TPU's systolic array, which is a grid of small compute units that pass data directly to their neighbors in lockstep, and the memory layout requirements that come with it. You do not need to derive any of this mathematically. The goal is the same kind of concept level understanding Lab 06 gave you for Apple's Metal kernel, extended to the other two hardware families by name.

Time box: 45 minutes to one hour.

Self-check question: can you say, in plain terms, one way a GPU's cache hierarchy differs from a TPU's, and why getting memory alignment wrong costs you speed on either one?

## Feature stores and caches in the ML/MLOps ecosystem

This is a fifth gap named in the founder's syllabus, separate from the four off-course units above because it sits outside inference mechanics entirely. The founder asked for familiarity with feature stores and the different kinds of caches used across the machine learning operations ecosystem, and noted this is territory where prior infrastructure work should already help. This course does not cover this territory at all, since it is scoped to on-device inference mechanics, not to the broader machine learning operations stack.

Content to cover in this slot: read one overview of what a feature store is, e.g. a central place that stores and serves the input values, called features, that a machine learning model consumes at both training time and serving time. Read one overview of the caching layers common in a production machine learning system, e.g. caching model predictions, caching feature lookups, and caching intermediate computation. Connect this to infrastructure and caching concepts you already know from prior systems work, since the underlying trade-offs, e.g. staleness versus latency, are the same trade-offs that show up in any caching system, not unique to machine learning.

Time box: 30 to 45 minutes, scheduled on Day 6 alongside the two off-course study topics above.

Self-check question: can you describe what a feature store does, in one sentence, and name one caching trade-off from your own past infrastructure work that also applies to caching model predictions?

## The two-audience test

The role this plan prepares for is developer relations at a model lab. The founder framed the test that role has to pass as finding a way to talk with a skeptical machine learning researcher who worries that the lab's one-bit quantization will hurt quality, while also being able to talk with a hospital chief technology officer who wants to deploy the model on a device. Use this as your self-assessment gate on Day 3, Day 6, and Day 7, and record each attempt in `SELF-ASSESSMENT.md`.

For each topic you want to check, e.g. the KV cache, the bandwidth ledger, or the quantization result, write two short explanations from the same set of facts:

- One explanation for a skeptical machine learning researcher who doubts that 1-bit quantization preserves model quality. This explanation can use precise terms this audience knows, e.g. perplexity, which is a score of how well a model predicts held out text, where lower is better, or cosine similarity, which is a measure of how closely two rows of numbers point in the same direction.
- One explanation for a non-technical hospital chief technology officer who is deciding whether to deploy this model on a device. This explanation should use plain terms and focus on what the CTO actually needs to decide, e.g. speed, memory footprint, and whether the model's accuracy is good enough for the intended use.

Both explanations must state the same underlying facts. The test is not that the plain explanation hides anything the technical one reveals. The test is that you can move between the two levels of detail without changing what is actually true.

## How I dogfood this plan

Using this plan means running it and recording evidence, not just reading it. Each day, add a row to `measurements.md` for any new number you produce, in the same table format the rest of this course already uses, e.g. the KV cache size and decode speedup rows already in that file. Each day, also add an entry to `SELF-ASSESSMENT.md` recording whether you met that day's gate, what evidence you have for it, e.g. a specific measurement or a specific explanation you can now give, and what you would still need to do to close any remaining gap.

Sharing this plan means forking both files. Anyone using this course as a template should copy `LEARNING-PLAN.md` and `SELF-ASSESSMENT.md` into their own fork, adjust the schedule to their own starting point and available time, and keep recording their own numbers and their own self-assessment entries as they go. The two files are the artifact. They are what makes this plan checkable, both by the person running it and by anyone else who wants to see whether the person actually did the work.

As you run the plan, keep using the communication formats that have already worked: the whiteboard model of understanding, runnable demos, and the end-user versus inference-ecosystem taxonomy.
