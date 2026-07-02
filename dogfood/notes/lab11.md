# Lab 11 — how our AI ran it

The capstone asks for a demo where Bonsai generates while the internals render live. We built a minimal but real one at [dogfood/capstone/](../capstone/): a Python SSE server ([server.py](../capstone/server.py)) plus a single-page UI ([index.html](../capstone/index.html)). It is a working core, not a shippable repo, and the deviations section below says exactly what we skipped.

## What we did

The server drives the MLX fork token by token and emits one JSON event per token over SSE. Each event carries the token text, the top-5 alternatives with probabilities, the cache offset and cache bytes, the inter-token latency, and running byte counters for bytes streamed and bytes saved versus the FP16 counterfactual [trace](../traces/lab11/01-sse-event-stream.txt).

Nothing is mocked: every field comes from the serving process, per the lab's "instrument, don't simulate" rule. The token, top-5 distribution, cache offset, and latency are read live from the model and cache objects, and the byte counters multiply the token count by the constants we measured earlier in the run, 1,158,654,496 weight bytes from Lab 05 and 147,456 cache bytes per token from Lab 03 [artifact](../capstone/WRITEUP.md). The write-up ties each gauge back to the trace that first produced its number, so a reader of the whitepaper can check the demo against the labs [artifact](../capstone/WRITEUP.md).

The four surfaces map one to one onto the lab's list:

1. Phase bar: the stream opens with a prefill event carrying `prompt_tokens` and `ttft_s`, then per-token events carry `itl_ms` [trace](../traces/lab11/01-sse-event-stream.txt).
2. KV cache gauge: `cache_offset` and `cache_bytes` grow by one position and 147,456 bytes per event [trace](../traces/lab11/01-sse-event-stream.txt).
3. Bandwidth ledger: `bytes_streamed` and `bytes_saved_vs_fp16` accumulate per token [trace](../traces/lab11/01-sse-event-stream.txt).
4. Token stream with distribution: each event carries the emitted token and its top-5 alternatives with probabilities [trace](../traces/lab11/01-sse-event-stream.txt).

We verified it live. TTFT for an 11-token prompt measured 0.113 s [artifact](../measurements.md); the captured SSE stream from a repeat run shows `ttft_s: 0.117` in its prefill event [trace](../traces/lab11/01-sse-event-stream.txt). Inter-token latency settled near 12 ms per token (the captured events range from 10.9 to 12.3 ms after the first), which is 80 to 90 tok/s [trace](../traces/lab11/01-sse-event-stream.txt). That is consistent with the exclusive llama-bench figure of 93.02 tok/s, slightly lower because the demo also computes and serializes the top-5 distribution per token [artifact](../measurements.md).

All four surfaces rendered live in the browser [trace](../traces/lab11/02-capstone-live-screenshot.png). The four-paragraph write-up the lab requires is committed as [WRITEUP.md](../capstone/WRITEUP.md).

One honest detail we want on the record: we decoded greedily on a base model, and it looped the prompt sentence. The stream shows " Explain why decode speed is set by memory bandwidth." emitted, then the same words again from token 10 onward [trace](../traces/lab11/01-sse-event-stream.txt). The demo displays that too, because it shows what the process does, not what a marketer would prefer.

## Deviations from the lab as written

- **The optional fifth surface was not built.** The lab offers a weight-group inspector "if time allows"; time did not allow, and the demo has the four required surfaces only [trace](../traces/lab11/02-capstone-live-screenshot.png).
- **The "ship it" polish was not done.** The lab asks for a README with a 90-second quickstart, a GIF, and an Apache license file. The capstone directory contains `server.py`, `index.html`, and `WRITEUP.md` and nothing else. A stranger can run it (the run command is in the module docstring of [server.py](../capstone/server.py)), but this is a working core, not a repo you would send cold, and the lab's verify step ("clone, run one command") holds only for a reader willing to read that docstring.
- **Output quality is what a base model gives you.** Greedy decoding produced a repetition loop rather than a polished answer [trace](../traces/lab11/01-sse-event-stream.txt). We kept it in the artifact, since the point of a glass box is that you can see it.

## Traces

The demo code itself is part of the evidence and is committed alongside the traces.

- [server.py](../capstone/server.py): the SSE serving loop against the MLX fork
- [index.html](../capstone/index.html): the single-page UI with the four surfaces
- [01-sse-event-stream.txt](../traces/lab11/01-sse-event-stream.txt): raw SSE capture, prefill event plus per-token JSON events with all fields
- [02-capstone-live-screenshot.png](../traces/lab11/02-capstone-live-screenshot.png): all four surfaces rendering live in the browser
- [WRITEUP.md](../capstone/WRITEUP.md): the required one-page write-up, mapping each gauge to the measurement it reproduces
