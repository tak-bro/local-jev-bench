#!/usr/bin/env bash
# Serve Perplexity's pplx-decider-flash-v1.3 (Apache-2.0; Qwen3.5-4B distilled from the 27B v1.3) behind
# serve/predict_server.py, on localhost:${PPLX_PORT:-8160}, on Metal in bf16. v1.3 is not in Ollaya's library (its
# `pplx-decider:flash` is v1.2, the `pplx-decider` engine); the snapshot ships its own `pplx_decider` source and the
# adapter runs the card's reference path, one request per call. The Locate adapter is not downloaded: no set asks a
# locate question. /health names the repo revision.
#   scripts/serve-pplx.sh
#   scripts/serve-pplx.sh --print-name    # the model name the bench sends and expects
set -euo pipefail

repo=perplexity-ai/pplx-decider-flash-v1.3 rev=3df8d577c17facbdc995536bfb65785f1582a1e6
name="${repo#*/}@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${PPLX_PORT:-8160}
require_free_port "$port"

cd "$(dirname "$0")/.."
# Cached after the first download; the revision pins the exact files, the source tree and requirements.txt included.
model=$(uv run hf download "$repo" --revision "$rev" --exclude 'locate-span/*' --quiet)
exec uv run --no-project --python 3.12 --with-requirements "$model/requirements.txt" \
    python serve/predict_server.py --backend pplx --model "$model" --name "$name" --port "$port"
