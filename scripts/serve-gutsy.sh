#!/usr/bin/env bash
# Serve gutsy-0.8b v0.4 (Apache-2.0; a full fine-tune of Qwen3.5-0.8B, Q8_0 GGUF, the author's reference quant) with
# its own `gutsy-inference serve`, whose /v1/systemone answers in TypeSafe's wire format, on
# localhost:${GUTSY_PORT:-8120}. gutsy runs llama.cpp on the CPU (its config's n_gpu_layers 0), as its author ships it.
# The model is registered under its file and repo revision, which /v1/models reports and bench/run.py checks.
#   uv tool install "gutsy-inference @ git+https://github.com/kouhxp/gutsy@db5c2ec62fc81703938adbd714915b53a9fb0de1#subdirectory=gutsy-inference"
#   scripts/serve-gutsy.sh
#   scripts/serve-gutsy.sh --print-name    # the model name the bench sends and expects
set -euo pipefail

commit=db5c2ec62fc81703938adbd714915b53a9fb0de1
repo=kouhxp/gutsy rev=f9995fe26a337f1a4ea3f1a5ed38c9799e5a8f63
name="gutsy-0.8b-v04-q8_0@${rev:0:7}"
if [ "${1:-}" = --print-name ]; then
    echo "$name"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${GUTSY_PORT:-8120}
require_free_port "$port"

installed=$(uv tool list --show-version-specifiers 2>/dev/null | awk '$1 == "gutsy-inference"') || true
case "$installed" in
    *"@$commit"*) ;;
    *) echo "gutsy-inference is not ${commit:0:7}: ${installed:-not installed}" >&2; exit 1 ;;
esac

# Cached after the first download; the revision pins the exact files.
snap=$(cd "$(dirname "$0")/.." && uv run hf download "$repo" gutsy-0.8b-v04-q8_0.gguf gutsy-0.8b-v04.calibration.json \
    --revision "$rev" --quiet)
config=${GUTSY_HOME:-$HOME/.local/opt/gutsy}/models.json
mkdir -p "$(dirname "$config")"
# models.example.json's Q8_0 entry, with absolute paths.
cat > "$config" <<EOF
{"default": "$name",
 "models": {"$name": {"gguf": "$snap/gutsy-0.8b-v04-q8_0.gguf", "calibration": "$snap/gutsy-0.8b-v04.calibration.json",
                      "n_ctx": 8192, "reject_slot": true}},
 "n_threads": null, "n_gpu_layers": 0, "cache_entries": 4, "cache_mb": 512}
EOF
exec "${GUTSY:-gutsy-inference}" serve --config "$config" --host 127.0.0.1 --port "$port"
