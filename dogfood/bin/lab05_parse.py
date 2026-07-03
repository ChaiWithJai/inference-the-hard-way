"""Lab 05 — parse Q1_0_g128 by hand with struct/numpy only.

Steps 1-4 of docs/05-weights-on-disk.md, plus the step-3 sanity check the lab
asks for (bit order confirmed against the fork's dequantize_row_q1_0:
LSB-first within each byte, w = d if bit else -d).
"""
import struct, sys, glob
import numpy as np

path = glob.glob(sys.argv[1])[0]
f = open(path, "rb")

# ---- Step 1: header ----
magic = f.read(4)
version, n_tensors, n_kv = struct.unpack("<IQQ", f.read(20))
print("magic:", magic, "version:", version, "tensors:", n_tensors, "kv:", n_kv)
assert magic == b"GGUF"

# GGUF value readers
def r_str():
    (n,) = struct.unpack("<Q", f.read(8))
    return f.read(n).decode("utf-8", "replace")

SCALAR = {0:("<B",1),1:("<b",1),2:("<H",2),3:("<h",2),4:("<I",4),5:("<i",4),
          6:("<f",4),7:("<?",1),10:("<Q",8),11:("<q",8),12:("<d",8)}

def r_val(t):
    if t in SCALAR:
        fmt, n = SCALAR[t]
        return struct.unpack(fmt, f.read(n))[0]
    if t == 8:
        return r_str()
    if t == 9:  # array
        et, n = struct.unpack("<IQ", f.read(12))
        vals = [r_val(et) for _ in range(n)]
        return f"[array of {n} x type {et}]" if n > 12 else vals
    raise ValueError(f"unknown gguf type {t}")

print("\n--- metadata (selected) ---")
meta = {}
for _ in range(n_kv):
    k = r_str()
    (t,) = struct.unpack("<I", f.read(4))
    v = r_val(t)
    meta[k] = v
    if any(s in k for s in ("architecture", "context_length", "block_count",
                            "head_count", "file_type", "quantization",
                            "embedding_length", "feed_forward", "name")):
        print(f"{k} = {v}")

# ---- Step 2: tensor directory ----
GGML_TYPES = {0:"F32",1:"F16",2:"Q4_0",3:"Q4_1",8:"Q8_0",30:"BF16"}
tensors = []
for _ in range(n_tensors):
    name = r_str()
    (nd,) = struct.unpack("<I", f.read(4))
    shape = struct.unpack("<" + "Q"*nd, f.read(8*nd))
    dtype, off = struct.unpack("<IQ", f.read(12))
    tensors.append((name, shape, dtype, off))

print("\n--- first 20 tensors ---")
for name, shape, dtype, off in tensors[:20]:
    print(f"{name:34s} shape={shape} dtype={dtype}({GGML_TYPES.get(dtype,'?')}) off={off}")

dtypes = sorted({d for _,_,d,_ in tensors})
print("\ndistinct dtype enums in file:", dtypes)

# alignment: tensor data starts after header, aligned
align = meta.get("general.alignment", 32)
here = f.tell()
data_start = (here + align - 1) // align * align
print("tensor data starts at byte:", data_start, f"(alignment {align})")

# ---- Step 3: unpack one group of a large Q1_0 tensor ----
# find a layer-0 MLP projection that is NOT F32/F16 (i.e. the 1-bit payload)
target = next(t for t in tensors if "blk.0.ffn_down" in t[0])
name, shape, dtype, off = target
print(f"\ntarget tensor: {name} shape={shape} dtype_enum={dtype} offset={off}")

f.seek(data_start + off)
scale = np.frombuffer(f.read(2), dtype=np.float16)[0]
raw16 = f.read(16)
bits_lsb = np.unpackbits(np.frombuffer(raw16, dtype=np.uint8), bitorder="little")
w = scale.astype(np.float32) * (2.0 * bits_lsb - 1.0)
print("group scale s_g:", scale)
print("first 16 packed bytes:", raw16.hex())
print("first 16 weights (LSB-first unpack):", w[:16])
print("unique reconstructed values:", np.unique(w))

# what the lab's sample code (default MSB-first unpackbits) would have given:
bits_msb = np.unpackbits(np.frombuffer(raw16, dtype=np.uint8))
mismatch = int((bits_msb != bits_lsb).sum())
print(f"MSB-first vs LSB-first: {mismatch}/128 positions differ "
      "(lab sample uses numpy default MSB-first; fork dequant is LSB-first)")

# ---- Step 4: arithmetic of the format ----
bpw = (2*8 + 128) / 128
print("\nbits per weight:", bpw)
params = 8.19e9
pred = params * bpw / 8
import os
actual = os.path.getsize(path)
print(f"predicted file size: {pred/1e9:.3f} GB ; actual file on disk: {actual/1e9:.3f} GB")
print("every weight is ±scale:", set(np.unique(w)) == {np.float32(-scale), np.float32(scale)})
