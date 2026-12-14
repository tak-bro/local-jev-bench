#!/usr/bin/env bash
# Serve JevAlt's Deem-4B (Apache-2.0; the English model of the three, a LoRA on a 4B base, Q8_0 GGUF) with its own
# `jevalt serve`, whose /v1/systemone answers in TypeSafe's wire format, on localhost:${JEVALT_PORT:-8130}. jevalt runs
# llama.cpp on the CPU (its backend's n_gpu_layers 0), as its author ships it. /health reports only "Deem-4B", so the
# weights' revision is pinned here. jevalt reads calibration.json from the repo's main branch, so this refuses to start
# when main has moved past the pinned revision.
#   uv tool install "jevalt[serve,gguf] @ git+https://github.com/mertkayacs/jevalt@3ba35908a27b41d679932370f7f3baa2c830b2e1" --with huggingface_hub
#   scripts/serve-jevalt.sh
set -euo pipefail

commit=3ba35908a27b41d679932370f7f3baa2c830b2e1
# The repo moved from mertkayacs/ to eschatialabs/; jevalt's default still names the old one.
repo=eschatialabs/Deem-4B-GGUF file=Deem-4B-Q8_0.gguf rev=8f30f44881052e93e7bede109e694d4052382833

source "$(dirname "$0")/lib.sh"
port=${JEVALT_PORT:-8130}
require_free_port "$port"

installed=$(uv tool list --show-version-specifiers 2>/dev/null | awk '$1 == "jevalt"') || true
case "$installed" in
    *"@$commit"*) ;;
    *) echo "jevalt is not ${commit:0:7}: ${installed:-not installed}" >&2; exit 1 ;;
esac

cd "$(dirname "$0")/.."
# Cached after the first download; the revision pins the exact file.
gguf=$(uv run hf download "$repo" "$file" --revision "$rev" --quiet)
main=$(uv run hf download "$repo" calibration.json --quiet)
if [[ $main != *"/snapshots/$rev/"* ]]; then
    echo "$repo main is no longer ${rev:0:7} ($main); jevalt would read another calibration" >&2
    exit 1
fi
exec "${JEVALT:-jevalt}" serve --backend gguf --model "$repo" --file "$gguf" --host 127.0.0.1 --port "$port"
