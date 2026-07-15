#!/bin/zsh
set -euo pipefail

PROFILE_DIR="$(cd "$(dirname "$0")" && pwd)"
TRACE_DIR="$PROFILE_DIR/traces"
MODEL="${BONSAI_MODEL:-prism-ml/Ternary-Bonsai-27B-mlx-2bit}"
BASE_URL="${BONSAI_BASE_URL:-http://127.0.0.1:8080/v1}"
PROFILE_PYTHON="${BONSAI_PROFILE_PYTHON:-python3}"
CACHE_ROOT="${HF_HOME:-$HOME/.cache/huggingface-local}/hub"
MODEL_CACHE="$CACHE_ROOT/models--prism-ml--Ternary-Bonsai-27B-mlx-2bit"

mkdir -p "$TRACE_DIR"

capture() {
  local output="$1"
  shift
  local started ended exit_code=0
  started="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  "$@" > "$output" 2>&1 || exit_code=$?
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
  "revision=\$(cat '$MODEL_CACHE/refs/main'); model_file='$MODEL_CACHE/snapshots/'\$revision'/model.safetensors'; du -sh '$MODEL_CACHE' 2>/dev/null; find '$MODEL_CACHE' -type f -not -path '*/.locks/*' -exec stat -f '%z %N' {} + 2>/dev/null | sort -nr | head -30; echo; stat -f '%z %N' \$model_file; shasum -a 256 \$model_file; echo; echo \$revision"

capture "$TRACE_DIR/03-server-models.txt" zsh -c \
  "curl --fail --silent --show-error '$BASE_URL/models'; echo; '$PROFILE_PYTHON' -c 'import importlib.metadata, mlx_lm, platform; print({\"python\": platform.python_version(), \"mlx\": importlib.metadata.version(\"mlx\"), \"mlx_lm\": importlib.metadata.version(\"mlx-lm\")})' 2>/dev/null || echo 'mlx_lm package versions unavailable in the selected profile Python'"

find_mlx_server_pid() {
  local pid comm rss best_pid="" best_rss=0

  while read -r pid; do
    [[ -n "$pid" && "$pid" != "$$" && "$pid" != "$PPID" ]] || continue
    comm="$(ps -o comm= -p "$pid" 2>/dev/null | xargs basename 2>/dev/null || true)"
    case "$comm" in
      python|python[0-9]*|uv) ;;
      *) continue ;;
    esac
    rss="$(ps -o rss= -p "$pid" 2>/dev/null | tr -d ' ' || true)"
    [[ "$rss" == <-> ]] || continue
    if (( rss > best_rss )); then
      best_pid="$pid"
      best_rss="$rss"
    fi
  done < <(pgrep -f "mlx_lm.server.*Ternary-Bonsai-27B-mlx-2bit" || true)

  echo "$best_pid"
}

SERVER_PID="${BONSAI_SERVER_PID:-$(find_mlx_server_pid)}"

PROFILE_ARGS=(--base-url "$BASE_URL" --model "$MODEL")
if [[ -n "$SERVER_PID" ]]; then
  PROFILE_ARGS+=(--server-pid "$SERVER_PID")
else
  echo "No separate server process found; process RSS sampling is disabled." >&2
fi

capture "$TRACE_DIR/04-generation-profile.txt" "$PROFILE_PYTHON" -u \
  "$PROFILE_DIR/profile_server.py" "${PROFILE_ARGS[@]}"

if [[ -n "$SERVER_PID" ]]; then
  capture "$TRACE_DIR/05-server-memory.txt" zsh -c \
    "ps -o pid,etime,%cpu,%mem,rss,vsz,command -p '$SERVER_PID'; memory_pressure | sed -n '1,35p'"
else
  rm -f "$TRACE_DIR/05-server-memory.txt"
fi

echo "Profile complete. Review $PROFILE_DIR/RESULTS.md and copy only traced values."
