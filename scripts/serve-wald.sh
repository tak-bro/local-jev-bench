#!/usr/bin/env bash
# Serve org2ai's Wald-4B v2.1 (Apache-2.0; Qwen3.5-4B, Q8_0 GGUF, which matches BF16 on all 231 public JevBench items)
# with its own `wald-serve-native`, whose /v1/systemone answers in TypeSafe's wire format, on
# localhost:${WALD_PORT:-8170}. It starts llama.cpp b13043's llama-server on the GGUF (Metal) and reads the option
# letters' probabilities from it, at the release's serving.json defaults: effort `none` (one pass, no generated
# tokens) and its prompt format. One slot and an 8192-token context, as the other llama-server engines here. The
# server package ships inside the GGUF repo (v2.1/server), installed from the pinned snapshot. /v1/models reports the
# name given here (GGUF file plus repo revision).
#   uv tool install <snapshot of org2ai/Wald-4B-GGUF@7ebcb9e>/v2.1/server --with transformers==5.17.0 --with torch==2.8.0
# (its frozen prompt builder imports torch; the weights run in llama-server, not torch)
#   scripts/serve-wald.sh
#   scripts/serve-wald.sh --print-name    # the model name the bench sends and expects
set -euo pipefail

version=0.2.1 build=13043
repo=org2ai/Wald-4B-GGUF file=Wald-4B-v2.1-Q8_0.gguf rev=7ebcb9e0d2c20cd95afa71dd003800f61c6d479d
name="${file%.gguf}@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${WALD_PORT:-8170}
require_free_port "$port"
# The llama-server it starts listens here.
backend_port=${WALD_BACKEND_PORT:-8171}
require_free_port "$backend_port"

installed=$(uv tool list 2>/dev/null | awk '$1 == "wald-serve" {print $2}') || true
if [ "$installed" != "v$version" ]; then
    echo "wald-serve is not $version: ${installed:-not installed}" >&2
    exit 1
fi
server=${LLAMA_SERVER:-$HOME/.local/opt/llama.cpp/b$build/llama-b$build/llama-server}
llama_version=$("$server" --version 2>&1) || true
if [[ $llama_version != *"build $build,"* ]]; then
    echo "$server is not llama.cpp build $build: $llama_version" >&2
    exit 1
fi

# Cached after the first download; the revision pins the exact files.
snap=$(cd "$(dirname "$0")/.." && uv run hf download "$repo" --include "$file" --include 'v2.1/*' --revision "$rev" --quiet)
exec "${WALD:-wald-serve-native}" --gguf "$snap/$file" --tokenizer-dir "$snap/v2.1" --served "$name" \
    --llama-server "$server" --llama-parallel 1 --max-model-len 8192 --vllm-port "$backend_port" \
    --host 127.0.0.1 --port "$port"
