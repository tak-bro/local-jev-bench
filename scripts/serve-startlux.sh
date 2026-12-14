#!/usr/bin/env bash
# Serve StartLux-Decision v1.1 4B or 0.8B Instant (CC BY-NC 4.0) with its own `startlux-decide serve`, whose
# /v1/systemone answers in TypeSafe's wire format, on localhost:${STARTLUX_PORT:-8060}, on the MLX backend (8-bit
# builds). Both sizes share the port; the name (folder plus repo revision) is what bench/run.py checks /health against
# before it measures.
#   uv tool install "startlux-decide[mlx] @ git+https://github.com/StartLuxLabs/StartLux-Decision@v1.1.0"
#   scripts/serve-startlux.sh            # 4B (the default)
#   scripts/serve-startlux.sh 0.8b
#   scripts/serve-startlux.sh --print-name         # the model name /health reports (4B)
#   scripts/serve-startlux.sh 0.8b --print-name
set -euo pipefail

version=1.1.0
size=4b
if [ "${1:-}" = 4b ] || [ "${1:-}" = 0.8b ]; then
    size=$1
    shift
fi
case $size in
    4b) repo=startlux-models/StartLux-Decision-v1.1-4B-Instant-MLX-8bit rev=56f18acdc9502c44fdb80234c09a2276e3398916 ;;
    0.8b) repo=startlux-models/StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit rev=f2fb5855d8d3bc5c3041bb97f2786950a90c6cfe ;;
esac
case ${1:-} in
    '' | --print-name) ;;
    *) echo "usage: $0 [4b|0.8b] [--print-name]" >&2; exit 2 ;;
esac
name="${repo#*/}@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${STARTLUX_PORT:-8060}
require_free_port "$port"

server=${STARTLUX:-startlux-decide}
installed=$(uv tool list 2>/dev/null | awk '$1 == "startlux-decide" {print $2}') || true
if [ "$installed" != "v$version" ]; then
    echo "startlux-decide is not $version: ${installed:-not installed}" >&2
    exit 1
fi

# Cached after the first download; the revision pins the exact files.
model=$(cd "$(dirname "$0")/.." && uv run hf download "$repo" --revision "$rev" --quiet)

exec "$server" serve --model "$model" --name "$name" --backend mlx --host 127.0.0.1 --port "$port"
