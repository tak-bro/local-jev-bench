#!/usr/bin/env bash
# Serve a decision GGUF (ggml-org's Clef, Julia-1, lev, OpenJev; LiquidAI's d1; StandardThinking's StandardOne) with
# llama.cpp's llama-server, whose /v1/systemone answers in TypeSafe's wire format, on localhost:${LLAMA_PORT:-8020}. All
# of them share the port; the alias (GGUF file plus repo revision) is what bench/run.py checks /v1/models against
# before it measures.
#   scripts/serve-llama.sh clef-flash                # ggml-org/Clef-Flash-GGUF Q8_0
#   scripts/serve-llama.sh clef                      # ggml-org/Clef-GGUF Q4_K_M (27B)
#   scripts/serve-llama.sh julia-1                   # ggml-org/Julia-1-GGUF Q8_0 (144M ModernBERT)
#   scripts/serve-llama.sh lev                       # ggml-org/lev-GGUF Q8_0 (4B)
#   scripts/serve-llama.sh openjev                   # ggml-org/OpenJev-GGUF Q4_K_M (27B, text only)
#   scripts/serve-llama.sh d1-2b                     # LiquidAI/d1-2B-GGUF Q8_0 (text only)
#   scripts/serve-llama.sh d1-3b                     # LiquidAI/d1-3B-GGUF Q8_0 (text only)
#   scripts/serve-llama.sh standardone-3b            # StandardThinking/StandardOne-3B-GGUF Q8_0 (text only)
#   scripts/serve-llama.sh standardone-8b            # StandardThinking/StandardOne-8B-GGUF Q8_0 (text only)
#   scripts/serve-llama.sh --print-alias clef-flash  # the model name the bench sends and expects
# llama-server comes from a llama.cpp release, unpacked so that LLAMA_SERVER (default below) points at it. The engines
# measured first stay on b11403 (https://github.com/ggml-org/llama.cpp/releases/tag/b11403): /v1/systemone
# (ggml-org/llama.cpp#29818) and the clef architecture (#29831) were merged on 2026-10-02 and 10-03, after Homebrew's
# 0.5.0 (build 11146). d1 and StandardOne need b13043 (2026-12-07): b11403 does not know d1's `lfm3` architecture.
set -euo pipefail

build=11403
print_alias=
if [ "${1:-}" = --print-alias ]; then
    print_alias=1
    shift
fi
case ${1:-} in
    clef-flash) repo=ggml-org/Clef-Flash-GGUF file=Clef-Flash-Q8_0.gguf rev=4a7a08c09bc63baf043b62b5ba89dd67a0357d95 ;;
    clef) repo=ggml-org/Clef-GGUF file=Clef-Q4_K_M.gguf rev=5f70656b6670c65eb85ad07a11efe211b5f211bd ;;
    julia-1) repo=ggml-org/Julia-1-GGUF file=Julia-1-Q8_0.gguf rev=1e6b48a6983d7467f8eedc2cb0d21267b5fc052d ;;
    lev) repo=ggml-org/lev-GGUF file=lev-Q8_0.gguf rev=2ef3b3c3ab3defcab1058ab34cac52c467fa9304 ;;
    openjev) repo=ggml-org/OpenJev-GGUF file=OpenJev-Q4_K_M.gguf rev=d2c376d11b6c466ab7bdc9fa458ace41cdf3e776 ;;
    d1-2b) repo=LiquidAI/d1-2B-GGUF file=d1-2B-Q8_0.gguf rev=4a181094d1b6addfaa3a0956f78e7ab2aa406a0c build=13043 ;;
    d1-3b) repo=LiquidAI/d1-3B-GGUF file=d1-3B-Q8_0.gguf rev=bb1e436ea78eb96a3f1acb6da865f70c2fbeb563 build=13043 ;;
    standardone-3b)
        repo=StandardThinking/StandardOne-3B-GGUF file=StandardOne-3B-Q8_0.gguf
        rev=0fd4d517e2d73d947151eb1c931e9fa203ddcab4 build=13043
        ;;
    standardone-8b)
        repo=StandardThinking/StandardOne-8B-GGUF file=StandardOne-8B-Q8_0.gguf
        rev=e3670b388a033a3176edeeead43f5c15718e3cb5 build=13043
        ;;
    *)
        echo "unknown engine: ${1:-} (clef-flash, clef, julia-1, lev, openjev, d1-2b, d1-3b, standardone-3b or standardone-8b)" >&2
        exit 2
        ;;
esac
alias="${file%.gguf}@${rev:0:7}"
if [ -n "$print_alias" ]; then
    echo "$alias"
    exit 0
fi

source "$(dirname "$0")/lib.sh"
port=${LLAMA_PORT:-8020}
require_free_port "$port"

server=${LLAMA_SERVER:-$HOME/.local/opt/llama.cpp/b$build/llama-b$build/llama-server}
version=$("$server" --version 2>&1) || true
if [[ $version != *"build $build,"* ]]; then
    echo "$server is not llama.cpp build $build: $version" >&2
    exit 1
fi

# Cached after the first download; the revision pins the exact file.
gguf=$(cd "$(dirname "$0")/.." && uv run hf download "$repo" "$file" --revision "$rev" --quiet)

# Clef (and the others, run the same way) evaluates the whole prompt (state, every question and option) in one batch, so it must fit in --ubatch-size.
# One slot: the other engines are measured one call at a time too.
exec "$server" -m "$gguf" --alias "$alias" \
    --host 127.0.0.1 --port "$port" \
    -ngl 99 -np 1 -c 8192 -b 8192 -ub 8192
