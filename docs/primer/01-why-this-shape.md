# Primer 01 — Why the Tutorial Is Shaped This Way

## The model to load

This tutorial prepares you to explain an inference system to a skeptical machine learning researcher and to a non-technical executive, without changing the facts between the two conversations. Every design decision in the tutorial serves that job.

## The objective

The target reader ships AI products and has been told, correctly, that their knowledge below the API is superficial. More vocabulary does not fix that. What fixes it is doing the work at each layer yourself. In these labs you parse the weight file byte by byte, read the kernel that consumes it, do the bandwidth arithmetic, and watch your speed prediction come true on your own machine.

The tutorial ends with three artifacts that show this depth to other people: a demo that displays the internals of inference as it runs (Lab 11), a table that reproduces the whitepaper's numbers on your hardware (Lab 10), and a session where you teach the material back (Lab 12).

## Why inference only

The tutorial covers inference only. That is a deliberate choice, not a gap. A frontier model is trained once, at a cost that starts around a hundred million dollars, by a small number of organizations. After that, the model runs on many machines for years, and every run costs money. So the cost of deployed AI is set at inference time.

The model this tutorial studies exists for the same reason. Someone took a model that was already trained and changed how its weights are stored and read. You can understand that change without any training knowledge. Primer 02 gives you the small amount of training background you need.

## Why the labs are in this order

The whole tutorial supports one sentence: every generated token streams the entire weight file through the memory bus. The three parts build it up in steps.

| Part | Labs | What it gives you |
|---|---|---|
| The moving parts | 00 to 04 | The terms in the sentence: token, weights, and the two phases |
| The bytes | 05 to 08 | The physical version: the file, the kernel, and the arithmetic |
| Prove it | 09 to 12 | The proof: other hardware, reproduction, a demo, and teaching it back |

The order follows the dependencies between labs. You cannot compute the size of the KV cache (Lab 03) before you have seen the attention heads it stores (Lab 02). You cannot check the bandwidth numbers (Lab 07) before you have benchmark results (Lab 04) and a byte count you trust because you parsed the file yourself (Lab 05).

## Why every lab has two gates

Every lab ends with the same two checks.

- **Verify.** A command whose output proves the lab worked. Tutorials often go wrong when a step fails silently and the reader continues, then hits a confusing error several labs later. Do not continue past a failed verify.
- **Say it out loud.** One paragraph you can speak without notes. The job this tutorial prepares you for is conversational, and explaining something is also how you retain it. If you have to reach for the page, reopen the lab.

## Why an extreme model, and one file of measurements

Bonsai is the teaching subject because it is extreme. At 1 bit per weight, you cannot rely on the usual FP16 conventions at any layer of the stack. You must decode the storage format by hand, the kernels are custom, and the speed difference is large enough to measure on a laptop. A common 4-bit model would let every layer stay abstract. The extreme case makes each layer visible, which is what a learner needs.

You keep one `measurements.md` file for the whole tutorial because the later labs are built from it. You will reuse every number you record, either as a row in Lab 10's reproduction table or as a value in Lab 11's demo.

## Unload these misconceptions

- **You need to understand training before inference.** Inference reads a frozen set of weights. How the weights got their values is a separate topic, and Primer 02 covers the small part you need.
- **The two gates are busywork.** The Verify gate catches silent failures before they compound. The Say it out loud gate rehearses the exact skill the tutorial builds.
- **A less extreme model would be easier to learn on.** A common format hides most of the stack behind defaults. The 1-bit format makes you handle every layer yourself.
- **This tutorial is about one vendor's model.** Bonsai is the example, not the topic. The bandwidth arithmetic applies to every model you will ever deploy.

## Check the model loaded

1. Why does the tutorial skip training?
   *The cost of deployed AI is set at inference time, and the model under study was made by optimizing a model that was already trained.*
2. What does each gate protect against?
   *Verify catches silent failures. Say it out loud catches understanding that would not survive a conversation.*
3. Why teach on a 1-bit model instead of a common 4-bit one?
   *At 1 bit, you cannot rely on standard conventions at any layer, so you have to see every layer.*
4. What is `measurements.md` for?
   *You reuse every number you record in Lab 10's reproduction table and Lab 11's demo.*
