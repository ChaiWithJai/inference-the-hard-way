# Lab 11 — Capstone: Glass-Box Inference

## Objective

Ship the artifact. The premise of this tutorial is that the inference surface is slept on — that showing *how* the model is inferring, progressively disclosed, is prime UI real estate that vendors hide. The capstone makes that claim in working code: a demo where Bonsai generates while the internals render live. Study becomes product; understanding becomes a repo you can send.

## What it shows

A local web UI (or notebook) driving the MLX fork token by token, rendering four live surfaces:

1. **Phase bar** — prefill vs decode, with time-to-first-token and inter-token latency measured live. (Lab 04)
2. **KV cache gauge** — tokens cached × 144 KB/token, growing in real time, with the 65K-context ceiling marked. (Lab 03)
3. **Bandwidth ledger** — bytes-streamed-per-token vs the FP16 counterfactual; a running "GB you did not move" counter. (Labs 05, 07)
4. **Token stream with distribution** — each emitted token with its top-k alternatives and probabilities, the honest version of "showing the thinking." (Lab 02)

Optional fifth surface if time allows: a weight-group inspector that displays one Q1_0_g128 group raw — 16 bytes of sign bits, one FP16 scale — decoding on hover. (Lab 05)

## Build notes

* Keep the serving loop in Python against the MLX fork; emit per-token events (token id, logprobs top-k, cache offset, timestamps) over a websocket or SSE to a single-page UI.
* Instrument, don't simulate. Every number on screen must come from the running process. The credibility of the artifact is that nothing is mocked.
* Ship it like you ship: README with a 90-second quickstart, one GIF, Apache license to rhyme with theirs.

## The write-up

One page, committed as `WRITEUP.md`, four paragraphs:

1. The claim (inference internals are the product surface, not plumbing) — in your own words, as you said it on the call.
2. The physics behind each gauge, citing your `measurements.md` numbers and the whitepaper sections they reproduce.
3. What building it taught you that reading didn't — one honest paragraph.
4. Where it goes next as an ecosystem asset: the embeddable "inference inspector" any local-model demo could ship with.

## The send

This artifact is built to be sent — to a hiring manager, a founder, a team you want to join or convince. Two links and three sentences:

> Here is a week of depth: a repo that rebuilds the Bonsai inference stack layer by layer against the public forks and whitepaper, and a demo that renders the internals — prefill/decode, KV cache, bandwidth — live while the model generates. The write-up maps every gauge to the whitepaper section it reproduces.

## Verify

A stranger can clone, run one command, and watch Bonsai generate with all four surfaces live. Anyone who knows the whitepaper can open WRITEUP.md and see its numbers reproduced independently.

## Say it out loud

"This is the demo I described in our call, built. The industry hides the inference chain; I think it's the highest-leverage surface a differentiated runtime has, because it makes the differentiation *visible* — you can watch the bandwidth you're not spending. Everything on screen is measured, nothing is mocked, and every gauge maps to a section of the whitepaper I reproduced by hand first."
