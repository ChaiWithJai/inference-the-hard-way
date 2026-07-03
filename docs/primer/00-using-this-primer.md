# Primer 00 — Using This Primer

## The model to load

The primer gives you the background ideas the labs assume. The labs then test each idea with measurements you take yourself. You do not need to memorize anything here, because every claim in the primer is checked by hand in a lab.

## What this is and what it is not

The labs are dense. They ask you to work with an unfamiliar architecture, an unfamiliar file format, and unfamiliar hardware limits at the same time, while you type commands. The primer covers the background ahead of time, so during the labs you can spend your attention on the measurements.

Each primer is a short read. It has no commands, and it takes five to eight minutes. Each one covers one idea:

| Primer | The idea it covers | The labs that use it |
|---|---|---|
| 01 | Why the tutorial is designed this way | all of them |
| 02 | A model is a frozen array of numbers | 02, 05, 08 |
| 03 | What a transformer is, and why the KV cache exists | 02, 03, 04 |
| 04 | The five stages between a checkpoint and running tokens | 05, 06, 07, 09 |

The primer is not a summary of the labs, and reading it does not replace them. The labs are where you check each idea against numbers from your own machine.

## Who should skip it

The primer is optional. Here is the self-test. Answer these out loud, without notes:

1. Why does decode barely benefit from more compute units, while prefill does?
2. What does GQA buy, and what does it cost?
3. What are the stages between a checkpoint on Hugging Face and tokens on your screen, and which stage decides the byte layout?

If you answered all three, go straight to [Lab 00](../00-prerequisites.md). If you had to look anything up, the primers will save you time during the labs.

## How the layers fit together

The tutorial introduces ideas in three layers.

1. The orientation gives you one sentence.
2. The primer explains the four ideas behind that sentence.
3. The labs check every claim from the first two layers with a number you measure.

Read the primers in order, once, before Lab 00. Do not study them. If a section feels obvious to you, move on.

## Check the model loaded

1. What is the primer for?
   *It covers the background ideas the labs assume, so during the labs you can focus on the measurements.*
2. What should you do if you pass the three-question self-test?
   *Skip the primer and start Lab 00.*
3. Do you need to memorize anything here?
   *No. Every claim is checked by hand in a lab.*
