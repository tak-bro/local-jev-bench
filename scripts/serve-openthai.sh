#!/usr/bin/env bash
# Serve iApp's OpenThai-SystemOne (Apache-2.0; Qwen3.5-0.8B-Base, continued-pretrained on Thai, with a 256-slot
# decision head) behind serve/predict_server.py, on localhost:${OPENTHAI_PORT:-8180}, on Metal in the package's
# off-CUDA float32. Its `openthai-systemone` package's own server loads the model only on the first request and names
# no model on /healthz, so the adapter calls the same client and /health names the repo revision. (Its Ollama build,
# iapp/openthai-systemone, has no decision capability in Ollama 0.40.21.)
#   scripts/serve-openthai.sh
#   scripts/serve-openthai.sh --print-name    # the model name the bench sends and expects
set -euo pipefail

version=0.1.0
repo=iapp/OpenThai-SystemOne rev=39f1067716ccd61f9981d7cb32e4bef365c7b5c5
name="${repo#*/}@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${OPENTHAI_PORT:-8180}
require_free_port "$port"

cd "$(dirname "$0")/.."
# Cached after the first download; the revision pins the exact files.
model=$(uv run hf download "$repo" --revision "$rev" --quiet)
exec uv run --no-project --python 3.12 --with "openthai-systemone==$version" \
    python serve/predict_server.py --backend openthai --model "$model" --name "$name" --port "$port"
