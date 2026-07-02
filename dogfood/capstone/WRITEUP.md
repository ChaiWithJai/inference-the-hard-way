# Glass-box inference — write-up

Lab 11 asks for four paragraphs. Here they are, with the run's own numbers.

## The claim

Inference internals are a product surface, not plumbing. A user watching Bonsai generate can see the two phases, the cache growing, and the bytes not being moved, and each of those is a fact about why this model exists. Vendors hide this surface. The demo shows it live.

## The physics behind each gauge

Every number on screen comes from the serving process in `server.py`. Nothing is mocked.

- **Phase bar.** TTFT measured 0.117 s for an 11-token prompt in the captured SSE run and 0.113 s in the browser run, and inter-token latency settled near 12 ms, about 80 to 90 tok/s (trace `../traces/lab11/01-sse-event-stream.txt`, screenshot `../traces/lab11/02-capstone-live-screenshot.png`). That agrees with the exclusive llama-bench figure of 93.02 tok/s (trace `../traces/lab04/02-bench-bonsai-8b.txt`) and sits under the 235.6 tok/s bandwidth ceiling computed in Lab 07 (trace `../traces/lab07/01-bandwidth-ledger-arithmetic.txt`).
- **KV cache gauge.** 144 KB per token, priced by hand in Lab 03 and matched by the logged cache growth (trace `../traces/lab03/01-kv-cache-price-grow-kill.txt`). The ceiling shown is 9.66 GB at 65,536 tokens, the corrected figure from Incident 3.
- **Bandwidth ledger.** 1,158,654,496 bytes per generated token, the exact file size parsed byte by byte in Lab 05 (trace `../traces/lab05/01-parse-gguf-by-hand.txt`), against the 16.38 GB FP16 counterfactual.
- **Token stream with distribution.** The top-5 alternatives and probabilities per token come from the same softmax printed in Lab 02 (trace `../traces/lab02/09-forward-pass-v2.txt`).

## What building it taught us that reading did not

The honest lesson is in the token stream itself: a base model decoded greedily loops the prompt sentence, and the demo shows that too, because the demo shows what the process does rather than what a marketer would like it to do. The other lesson was operational. The hard part of the build was not the UI or the physics; it was the bootstrap (the mlx fork build, the interpreter mismatch, the mlx-lm version pin), which is recorded lab by lab in `../FOOTGUNS.md`.

## Where it goes next

The server emits one JSON event per token (token, top-k, cache offset, latency, byte counters) over SSE. That event schema is the embeddable part: any local-model demo could ship the same inspector by emitting the same events, and the gauges would carry over unchanged.
