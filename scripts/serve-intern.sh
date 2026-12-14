#!/usr/bin/env bash
# Serve Intern-Decision (internlm, Apache-2.0; Qwen3.5 0.8B, 2B or 4B fine-tuned to read every question's option symbol
# at its own placeholder, one forward pass per request) behind serve/predict_server.py, on
# localhost:${INTERN_PORT:-8140}, on Metal in bf16. The model ships only `inference.py` (DecisionEngine.predict), so the
# adapter loads that module from the snapshot under the snapshot's own requirements.txt. /health names the size and the
# repo revision.
#   scripts/serve-intern.sh 4b
#   scripts/serve-intern.sh 4b --print-name    # the model name the bench sends and expects
set -euo pipefail

case ${1:-} in
    0.8b) repo=internlm/Intern-Decision-0.8B rev=42457fafd13d10d0b0d9be46cb30a23caa409994 ;;
    2b) repo=internlm/Intern-Decision-2B rev=85c5657708a09884ff9fd8d7f57789b410a97b33 ;;
    4b) repo=internlm/Intern-Decision-4B rev=38c9dafbbef52dd04bae943c0c6ac918419adfd5 ;;
    *) echo "usage: $0 0.8b|2b|4b [--print-name]" >&2; exit 2 ;;
esac
name="${repo#internlm/}@${rev:0:7}"
if [ "${2:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${INTERN_PORT:-8140}
require_free_port "$port"

cd "$(dirname "$0")/.."
# Cached after the first download; the revision pins the exact files, inference.py and requirements.txt included.
model=$(uv run hf download "$repo" --revision "$rev" --quiet)
exec uv run --no-project --python 3.12 --with-requirements "$model/requirements.txt" \
    python serve/predict_server.py --backend intern --model "$model" --name "$name" --port "$port"
