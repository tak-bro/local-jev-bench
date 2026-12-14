#!/usr/bin/env bash
# Serve forward-metric's sysone-typed-decisions-0.4B (Ettin-encoder-400m fully fine-tuned with `sysone` on the train
# split of typed-decisions, so in-distribution there) behind serve/predict_server.py, on localhost:${SYSONE_PORT:-8150},
# on Metal. It ships no server, only `SystemOneModel.load(...).predict()`. /health names the repo revision.
#   scripts/serve-sysone.sh
#   scripts/serve-sysone.sh --print-name    # the model name the bench sends and expects
set -euo pipefail

version=0.5.2
repo=forward-metric/sysone-typed-decisions-0.4B rev=5f3aa12ba11b229cf85486db531e30d5109b0ba6
name="sysone-typed-decisions-0.4B@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${SYSONE_PORT:-8150}
require_free_port "$port"

cd "$(dirname "$0")/.."
# Cached after the first download; the revision pins the exact files.
model=$(uv run hf download "$repo" --revision "$rev" --quiet)
exec uv run --no-project --python 3.12 --with "sysone==$version" \
    python serve/predict_server.py --backend sysone --model "$model" --name "$name" --port "$port"
