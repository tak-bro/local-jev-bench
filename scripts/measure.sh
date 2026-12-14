#!/usr/bin/env bash
# Start one engine's servers, wait until they answer, benchmark it on each set, and stop them, even when a step fails.
# Engines that need most of the Metal memory are measured this way one at a time.
#   scripts/measure.sh kev-9b bench/data/transfer-v4.jsonl bench/data/typed-decisions.jsonl
#   scripts/measure.sh anyjev-l0 bench/questions.jsonl bench/questions_ko.jsonl
# Without --reps, bench/run.py uses the protocol's reps per set (PROTOCOL_REPS). scripts/matrix.sh runs every engine.
# The AnyJev adapter restarts before every set: its L0 batch prior accumulates over every call it serves.
# A server already answering on an engine's port is refused, except Ollaya's daemon: the request names the model, so
# a running daemon is used as it is and only that model is unloaded afterwards.
# Server output goes to logs/<name>.log. MEASURE_START and MEASURE_READY_URL replace the engine's servers with one
# command, MEASURE_SCRIPTS the directory of serve-*.sh, MEASURE_BENCH the bench command (tests, one-off servers).
set -euo pipefail

cd "$(dirname "$0")/.."
reps=()
usage() { echo "usage: $0 [--reps N] <engine> <set.jsonl>..." >&2; exit 2; }
if [ "${1:-}" = --reps ]; then
    [ $# -ge 2 ] || usage
    reps=(--reps "$2")
    shift 2
fi
if [ $# -lt 2 ]; then
    usage
fi
engine=$1
shift
# bench/run.py's OLLAYA_018_TAGS: engine=tag for the Ollaya 0.18.0 library families measured by name.
ollaya_018_tags="largha-150m=largha:150m arbiter-4b=arbiter:4b snap-2b=snap:2b strands-2b=strands-decider:2b
    strands-e2b=strands-decider:e2b strands-e4b=strands-decider:e4b d3-nano=d3:nano d3-lite=d3:lite d3-mini=d3:mini
    d3-flash=d3:flash d3-edge=d3:edge decima-base=decima:base decima-small=decima:small decima-agent=decima:agent
    nli-deberta=nli:deberta-v3-large nli-modernbert=nli:modernbert-large gliclass-large=gliclass:large
    gliclass-v4-2b=gliclass-v4:2b gliclass-v4-9b=gliclass-v4:9b credence-e4b=credence:e4b
    credence-e4b-cal=credence:e4b-calibrated jeb-4b=jeb:4b jeb-9b=jeb:9b jeeves-9b=jeeves:9b cygnet-12b=cygnet:12b"
tag_018=
for pair in $ollaya_018_tags; do
    if [ "${pair%%=*}" = "$engine" ]; then
        tag_018=${pair#*=}
    fi
done
engine_018=${tag_018:+$engine}  # matches no engine name when empty
case $engine in
    "${engine_018:-/}") ;;
    ollaya | winnow | winnow-12b | ollaya-td | decider-2b | decider-4b | decision-eos | jevk5 | pplx-decider | coba-400m | coba-1b | nimble-v3 | sura-2b | sura-0.8b | d1-omni | decision2-kai | decision2-eos | decision2-sol | decision2-nox | decision2-lux | tev1-4b | tev1-0.8b | kev-0.8b | kev-4b | kev-9b | jeff | jeff-0.8b | anyjev-raw | anyjev-l0 | clm | clef-flash | clef | julia-1 | lev | openjev | d1-2b | d1-3b | standardone-3b | standardone-8b | drex-1.5 | opendecider-td | startlux-4b | startlux-0.8b | onejev-4b | jev-style-0.8b | jev-style-2b | rizzo-flow-4b | von | bev-decider | jev-9b | gutsy-0.8b | deem-4b | intern-0.8b | intern-2b | intern-4b | sysone-0.4b | pplx-decider-1.3 | wald-4b | openthai-0.8b) ;;
    *)
        echo "unknown engine: $engine" >&2
        exit 2
        ;;
esac

timeout=${MEASURE_READY_TIMEOUT:-600}
logs=${MEASURE_LOGS:-logs}
scripts=${MEASURE_SCRIPTS:-scripts}
read -ra bench <<< "${MEASURE_BENCH:-uv run python bench/run.py}"
mkdir -p "$logs"

pids=()
# stop <pid>: TERM the server's process group (the serve script and what it started), KILL it after 20 s.
stop() {
    local i
    kill -TERM -- "-$1" 2>/dev/null || return 0
    for ((i = 0; i < 400; i++)); do
        kill -0 -- "-$1" 2>/dev/null || break
        sleep 0.05
    done
    if kill -0 -- "-$1" 2>/dev/null; then
        echo "server $1 ignored TERM for 20s; killing it" >&2
        kill -KILL -- "-$1" 2>/dev/null || true
    fi
    wait "$1" 2>/dev/null || true
}
# shellcheck disable=SC2329  # called by the EXIT trap
stop_all() {
    local i
    unload  # while an Ollaya daemon this script started is still up: `ollaya stop` starts one if none answers
    for ((i = ${#pids[@]} - 1; i >= 0; i--)); do
        stop "${pids[i]}"
    done
    pids=()
}
# shellcheck disable=SC2329  # called by stop_all; Ollaya engines redefine it to unload their model
unload() { :; }
trap stop_all EXIT
trap 'exit 130' INT TERM

http_code() { curl -s -o /dev/null -m 2 -w '%{http_code}' "$1" || true; }

# start <name> <ready-url> <ok: 200|any> <command>...: run it in the background and wait until the URL answers
# (200: HTTP 200; any: any HTTP status, for a server with no GET route) while the process is still alive.
start() {
    local name=$1 url=$2 ok=$3 code pid deadline
    shift 3
    if [ "$(http_code "$url")" != 000 ]; then
        echo "$url already answers before $name starts; stop that server first" >&2
        exit 1
    fi
    set -m  # its own process group, so stopping it stops the children a serve script starts (uv run -> python)
    "$@" > "$logs/$name.log" 2>&1 &
    pid=$!
    set +m  # foreground commands stay in this group, so Ctrl-C reaches the trap
    pids+=("$pid")
    deadline=$((SECONDS + timeout))
    while true; do
        if ! kill -0 "$pid" 2>/dev/null; then
            echo "$name exited before it was ready; $logs/$name.log:" >&2
            tail -20 "$logs/$name.log" >&2
            exit 1
        fi
        code=$(http_code "$url")
        if [ "$code" = 200 ] || { [ "$ok" = any ] && [ "$code" != 000 ]; }; then
            return 0
        fi
        if [ "$SECONDS" -ge "$deadline" ]; then
            echo "$name not ready after ${timeout}s; see $logs/$name.log" >&2
            exit 1
        fi
        sleep 0.05
    done
}

ollaya_url=${OLLAYA_URL:-http://127.0.0.1:11435}
per_set=()
if [ -n "${MEASURE_START:-}" ]; then
    start "$engine" "${MEASURE_READY_URL:?MEASURE_READY_URL with MEASURE_START}" 200 bash -c "$MEASURE_START"
else
    case $engine in
        ollaya | winnow | winnow-12b | ollaya-td | decider-2b | decider-4b | decision-eos | jevk5 | pplx-decider | coba-400m | coba-1b | nimble-v3 | sura-2b | sura-0.8b | d1-omni | decision2-* | "${engine_018:-/}")
            model=${OLLAYA_MODEL:-laya}
            [ "$engine" = winnow ] && model=${WINNOW_MODEL:-winnow:e4b}
            [ "$engine" = winnow-12b ] && model=${WINNOW_12B_MODEL:-winnow:12b}
            [ "$engine" = ollaya-td ] && model=${OLLAYA_TD_MODEL:-laya:typed-decisions}
            [ "$engine" = decider-2b ] && model=${DECIDER_2B_MODEL:-decider}
            [ "$engine" = decider-4b ] && model=${DECIDER_4B_MODEL:-decider:4b}
            [ "$engine" = decision-eos ] && model=${DECISION_EOS_MODEL:-decision}
            [ "$engine" = jevk5 ] && model=${JEVK5_MODEL:-jevk5}
            [ "$engine" = pplx-decider ] && model=${PPLX_DECIDER_MODEL:-pplx-decider:flash}
            [ "$engine" = coba-400m ] && model=${COBA_400M_MODEL:-coba:400m}
            [ "$engine" = coba-1b ] && model=${COBA_1B_MODEL:-coba:1b}
            [ "$engine" = nimble-v3 ] && model=${NIMBLE_V3_MODEL:-nimble:9b-v3}
            [ "$engine" = sura-2b ] && model=${SURA_2B_MODEL:-sura:2b}
            [ "$engine" = sura-0.8b ] && model=${SURA_0_8B_MODEL:-sura:0.8b}
            [ "$engine" = d1-omni ] && model=${D1_OMNI_MODEL:-d1-omni}
            case $engine in decision2-*) model=decision2:${engine#decision2-} ;; esac
            if [ -n "$tag_018" ]; then
                model=$tag_018
            fi
            ollaya_bin=ollaya
            ollaya_env=()
            case $engine in
                pplx-decider | nimble-v3 | sura-2b | sura-0.8b | d1-omni | "${engine_018:-/}")
                    # Ollaya 0.7.3 cannot load these: a second daemon, 0.18.0 with its own model store, serves them
                    # (README Ports). bench/run.py refuses a daemon of another version.
                    ollaya_url=${OLLAYA_018_URL:-http://127.0.0.1:11436}
                    ollaya_bin=${OLLAYA_018_BIN:-$HOME/.local/ollaya-0.18/bin/ollaya}
                    ollaya_env=(OLLAYA_MODELS="${OLLAYA_018_MODELS:-$HOME/.ollaya-0.18/models}")
                    ;;
                decision2-*)
                    # Only Ollaya's main branch runs decision2: a third daemon, built at cd1022e, on 0.18.0's store.
                    ollaya_url=${OLLAYA_MAIN_URL:-http://127.0.0.1:11437}
                    ollaya_bin=${OLLAYA_MAIN_BIN:-$HOME/.local/ollaya-main/bin/ollaya}
                    ollaya_env=(OLLAYA_MODELS="${OLLAYA_018_MODELS:-$HOME/.ollaya-0.18/models}")
                    ;;
            esac
            if [ "$(http_code "$ollaya_url/api/tags")" != 200 ]; then
                start ollaya "$ollaya_url/api/tags" 200 \
                    env OLLAYA_HOST="${ollaya_url#http://}" ${ollaya_env[@]+"${ollaya_env[@]}"} "$ollaya_bin" serve
            fi
            # shellcheck disable=SC2329  # called by stop_all
            unload() {
                if ! OLLAYA_HOST="${ollaya_url#http://}" "$ollaya_bin" stop "$model" > "$logs/unload.log" 2>&1; then
                    echo "could not unload $model from $ollaya_url; it may still hold memory:" >&2
                    cat "$logs/unload.log" >&2
                fi
            }
            ;;
        tev1-4b | tev1-0.8b)
            # Ollama is the user's own daemon (the app or `ollama serve`): it is used as it is, never started or
            # stopped here, and only the measured model is unloaded afterwards.
            ollama_url=${OLLAMA_URL:-http://127.0.0.1:11434}
            model=tev1:${engine#tev1-}
            if [ "$(http_code "$ollama_url/api/version")" != 200 ]; then
                echo "Ollama does not answer on $ollama_url; start it first" >&2
                exit 1
            fi
            # shellcheck disable=SC2329  # called by stop_all
            unload() {
                if ! OLLAMA_HOST="${ollama_url#http://}" ollama stop "$model" > "$logs/unload.log" 2>&1; then
                    echo "could not unload $model from $ollama_url; it may still hold memory:" >&2
                    cat "$logs/unload.log" >&2
                fi
            }
            ;;
        kev-0.8b | kev-4b | kev-9b)
            start "$engine" "${KEV_URL:-http://127.0.0.1:8009}/v1/models" 200 "$scripts/serve-kev.sh" "$engine"
            ;;
        clef-flash | clef | julia-1 | lev | openjev | d1-2b | d1-3b | standardone-3b | standardone-8b)
            # /health answers 503 until the GGUF is loaded
            start "$engine" "${LLAMA_URL:-http://127.0.0.1:8020}/health" 200 "$scripts/serve-llama.sh" "$engine"
            ;;
        drex-1.5)
            # /health answers 503 until the GGUF is loaded
            start drex "${DREX_URL:-http://127.0.0.1:8040}/health" 200 "$scripts/serve-drex.sh"
            ;;
        opendecider-td)
            start opendecider "${OPENDECIDER_URL:-http://127.0.0.1:8050}/ready" 200 "$scripts/serve-opendecider.sh"
            ;;
        startlux-4b | startlux-0.8b)
            start startlux "${STARTLUX_URL:-http://127.0.0.1:8060}/health" 200 "$scripts/serve-startlux.sh" "${engine#startlux-}"
            ;;
        onejev-4b)
            # qev answers /health only after its llama-server child has loaded the GGUF
            start onejev "${ONEJEV_URL:-http://127.0.0.1:8070}/health" 200 "$scripts/serve-onejev.sh"
            ;;
        jev-style-0.8b | jev-style-2b)
            start jevstyle "${JEVSTYLE_URL:-http://127.0.0.1:8080}/healthz" 200 "$scripts/serve-jevstyle.sh" "${engine#jev-style-}"
            ;;
        rizzo-flow-4b)
            start rizzo "${RIZZO_URL:-http://127.0.0.1:8017}/health" 200 "$scripts/serve-rizzo.sh"
            ;;
        bev-decider)
            start bev "${BEV_URL:-http://127.0.0.1:8100}/v1/models" 200 "$scripts/serve-bev.sh"
            ;;
        jev-9b)
            # /health answers only after the weights are on the device
            start jev "${JEV_URL:-http://127.0.0.1:8110}/health" 200 "$scripts/serve-jev.sh"
            ;;
        gutsy-0.8b)
            # /v1/models answers only after the GGUF is loaded
            start gutsy "${GUTSY_URL:-http://127.0.0.1:8120}/v1/models" 200 "$scripts/serve-gutsy.sh"
            ;;
        intern-0.8b | intern-2b | intern-4b)
            # /health answers only after the weights are on the device
            start intern "${INTERN_URL:-http://127.0.0.1:8140}/health" 200 "$scripts/serve-intern.sh" "${engine#intern-}"
            ;;
        sysone-0.4b)
            start sysone "${SYSONE_URL:-http://127.0.0.1:8150}/health" 200 "$scripts/serve-sysone.sh"
            ;;
        pplx-decider-1.3)
            # /health answers only after the weights are on the device
            start pplx "${PPLX_URL:-http://127.0.0.1:8160}/health" 200 "$scripts/serve-pplx.sh"
            ;;
        openthai-0.8b)
            # /health answers only after the weights are on the device
            start openthai "${OPENTHAI_URL:-http://127.0.0.1:8180}/health" 200 "$scripts/serve-openthai.sh"
            ;;
        wald-4b)
            # wald-serve-native listens only after its llama-server has loaded the GGUF
            start wald "${WALD_URL:-http://127.0.0.1:8170}/v1/models" 200 "$scripts/serve-wald.sh"
            ;;
        deem-4b)
            start jevalt "${JEVALT_URL:-http://127.0.0.1:8130}/health" 200 "$scripts/serve-jevalt.sh"
            ;;
        von)
            start von "${VON_URL:-http://127.0.0.1:8030}/health" 200 "$scripts/serve-von.sh"
            ;;
        jeff | jeff-0.8b)
            checkpoint=checkpoints/jeff-2b
            [ "$engine" = jeff-0.8b ] && checkpoint=checkpoints/jeff-0.8b
            start jeff "${JEFF_URL:-http://127.0.0.1:8765}/health" 200 \
                env JEFF_CHECKPOINT="$checkpoint" "$scripts/serve-jeff.sh"
            ;;
        anyjev-raw | anyjev-l0)
            start llm "${ANYJEV_LLM_URL:-http://127.0.0.1:8092}/v1/models" 200 \
                "$scripts/serve-llm.sh" Qwen/Qwen3-8B 8092 qwen3-8b
            per_set=(anyjev "${ANYJEV_URL:-http://127.0.0.1:8710}/" any "$scripts/serve-anyjev.sh")
            ;;
        clm)
            start embed http://127.0.0.1:8090/v1/models 200 "$scripts/serve-embed.sh" Qwen/Qwen3-8B 8090 qwen3-8b
            start clm "${CLM_URL:-http://127.0.0.1:8700}/" any "$scripts/serve-clm.sh"
            ;;
    esac
fi

failed=()
for set in "$@"; do
    if [ ${#per_set[@]} -gt 0 ]; then
        start "${per_set[@]}"
    fi
    "${bench[@]}" --engine "$engine" --questions "$set" ${reps[@]+"${reps[@]}"} || failed+=("$set")
    if [ ${#per_set[@]} -gt 0 ]; then
        stop "${pids[${#pids[@]} - 1]}"
        unset 'pids[${#pids[@]}-1]'
    fi
done
if [ ${#failed[@]} -gt 0 ]; then
    echo "failed sets: ${failed[*]}" >&2
    exit 1
fi
