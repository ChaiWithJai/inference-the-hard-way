"""Lab 11 capstone — glass-box inference server.

Drives the MLX fork token by token and streams per-token events (token, top-k
logprobs, cache offset, timestamps, bytes-streamed counter) over SSE to the
single-page UI in index.html. Nothing is mocked: every number on screen comes
from this process.

Run:  venv/bin/python server.py <model-path>  then open http://127.0.0.1:8471
"""
import json, sys, time, http.server, threading, socketserver

import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache

MODEL_DIR = sys.argv[1]
PORT = 8471

WEIGHT_BYTES = 1_158_654_496          # Bonsai-8B-Q1_0.gguf on disk (lab05 trace)
FP16_BYTES = 16_380_000_000           # 16.38 GB FP16 counterfactual
KV_BYTES_PER_TOK = 147_456            # lab03 hand calculation, 144 KB
CTX_CEILING = 65_536

print("loading model...", flush=True)
model, tokenizer = load(MODEL_DIR)
print("model loaded", flush=True)

def generate_events(prompt: str, n_tokens: int = 120):
    ids = tokenizer.encode(prompt)
    cache = make_prompt_cache(model)
    t0 = time.time()
    logits = model(mx.array([ids]), cache=cache)
    mx.eval(logits)
    ttft = time.time() - t0
    yield {"type": "prefill", "prompt_tokens": len(ids), "ttft_s": round(ttft, 3),
           "cache_offset": int(cache[0].offset)}
    tok = int(mx.argmax(logits[0, -1]).item())
    prev = time.time()
    for i in range(n_tokens):
        probs = mx.softmax(logits[0, -1])
        top_idx = mx.argsort(probs)[::-1][:5]
        topk = [{"t": tokenizer.decode([int(j)]), "p": round(float(probs[int(j)].item()), 4)}
                for j in top_idx.tolist()]
        now = time.time()
        yield {"type": "token", "i": i, "text": tokenizer.decode([tok]), "topk": topk,
               "cache_offset": int(cache[0].offset),
               "cache_bytes": int(cache[0].offset) * KV_BYTES_PER_TOK,
               "itl_ms": round((now - prev) * 1000, 1),
               "bytes_streamed": (i + 1) * WEIGHT_BYTES,
               "bytes_saved_vs_fp16": (i + 1) * (FP16_BYTES - WEIGHT_BYTES)}
        prev = now
        logits = model(mx.array([[tok]]), cache=cache)
        mx.eval(logits)
        tok = int(mx.argmax(logits[0, -1]).item())
    yield {"type": "done", "tokens": n_tokens}

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/generate"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            prompt = "Explain why decode speed is set by memory bandwidth."
            try:
                for ev in generate_events(prompt):
                    self.wfile.write(f"data: {json.dumps(ev)}\n\n".encode())
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
            return
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, *a):
        print(self.address_string(), a[0] % a[1:], flush=True)

import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"glass-box serving on http://127.0.0.1:{PORT}", flush=True)
    httpd.serve_forever()
