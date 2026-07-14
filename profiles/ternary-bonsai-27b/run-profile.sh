#!/bin/zsh
set -u

PROFILE_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$PROFILE_DIR/../.." && pwd)"
TRACE_DIR="$PROFILE_DIR/traces"
MODEL="${BONSAI_MODEL:-prism-ml/Ternary-Bonsai-27B-mlx-2bit}"
BASE_URL="${BONSAI_BASE_URL:-http://127.0.0.1:8080/v1}"
CACHE_ROOT="${HF_HOME:-$HOME/.cache/huggingface-local}/hub"
MODEL_CACHE="$CACHE_ROOT/models--prism-ml--Ternary-Bonsai-27B-mlx-2bit"

mkdir -p "$TRACE_DIR"

capture() {
  local output="$1"
  shift
  local started ended exit_code
  started="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  "$@" > "$output" 2>&1
  exit_code=$?
  ended="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  local temp="${output}.with-header"
  {
    echo "# command: $*"
    echo "# start: $started"
    echo "# exit: $exit_code"
    echo "# end: $ended"
    echo
    cat "$output"
  } > "$temp"
  mv "$temp" "$output"
  cat "$output"
  return $exit_code
}

capture "$TRACE_DIR/01-system.txt" zsh -c \
  'sw_vers; system_profiler SPHardwareDataType | sed -n "1,30p"; sysctl -n hw.memsize'

capture "$TRACE_DIR/02-model-and-files.txt" zsh -c \
  "du -sh '$MODEL_CACHE' 2>/dev/null; find '$MODEL_CACHE' -type f -not -path '*/.locks/*' -exec stat -f '%z %N' {} + 2>/dev/null | sort -nr | head -30"

capture "$TRACE_DIR/03-server-models.txt" curl --fail --silent --show-error \
  "$BASE_URL/models"

capture "$TRACE_DIR/04-generation-profile.txt" python3 \
  "$PROFILE_DIR/profile_server.py" --base-url "$BASE_URL" --model "$MODEL"

SERVER_PID="$(pgrep -f "mlx_lm.server.*Ternary-Bonsai-27B-mlx-2bit" | head -1)"
capture "$TRACE_DIR/05-server-memory.txt" zsh -c \
  "ps -o pid,etime,%cpu,%mem,rss,vsz,command -p '$SERVER_PID'; memory_pressure | sed -n '1,35p'"

echo "Profile complete. Review $PROFILE_DIR/RESULTS.md and copy only traced values."
