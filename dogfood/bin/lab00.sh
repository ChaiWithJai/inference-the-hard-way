#!/bin/zsh
# Lab 00 runner: every step traced. Fails fast per step but continues the chain
# so we keep failing traces as evidence.
set -u
export PATH="/opt/homebrew/bin:$PATH"
T="/Users/jaybhagat/projects/inference-the-hard-way/dogfood/bin/trace"
ITHW="$HOME/ithw"

$T lab00 brew-install-cmake brew install cmake
mkdir -p "$ITHW"
cd "$ITHW"
$T lab00 clone-llamacpp-fork git clone --depth 1 https://github.com/PrismML-Eng/llama.cpp
$T lab00 clone-mlx-fork git clone --depth 1 https://github.com/PrismML-Eng/mlx

# Course says "Python 3.11+, PyTorch (CPU is fine), NumPy". System python is 3.14
# with no torch wheel; use brew python3.13 in a venv (footgun logged).
$T lab00 venv-create /opt/homebrew/bin/python3.13 -m venv "$ITHW/venv"
$T lab00 venv-pip-install "$ITHW/venv/bin/pip" install --quiet torch numpy transformers "huggingface_hub[cli]" mlx mlx-lm

# Models. FP16 baseline (16.38 GB) does not fit in free disk; Lab 00 allows Q4.
HF="$ITHW/venv/bin/hf"
$T lab00 pull-bonsai-8b-gguf "$HF" download prism-ml/Bonsai-8B-gguf --local-dir "$ITHW/models/Bonsai-8B-gguf"
$T lab00 pull-bonsai-8b-mlx "$HF" download prism-ml/Bonsai-8B-mlx-1bit --local-dir "$ITHW/models/Bonsai-8B-mlx-1bit"
$T lab00 pull-bonsai-1.7b-gguf "$HF" download prism-ml/Bonsai-1.7B-gguf --local-dir "$ITHW/models/Bonsai-1.7B-gguf"
$T lab00 pull-qwen3-8b-q4 "$HF" download Qwen/Qwen3-8B-GGUF Qwen3-8B-Q4_K_M.gguf --local-dir "$ITHW/models/Qwen3-8B-GGUF"

# Build llama.cpp with Metal.
cd "$ITHW/llama.cpp"
$T lab00 cmake-configure cmake -B build -DGGML_METAL=ON
$T lab00 cmake-build cmake --build build -j

# Inventory what we now have.
$T lab00 model-files-on-disk sh -c "ls -l $ITHW/models/*/ ; du -sh $ITHW/models/* ; df -h / | tail -1"
echo "LAB00 CHAIN DONE"
