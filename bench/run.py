"""Smoke-test and benchmark local System One engines over the TypeSafe `/v1/systemone` wire format.

    uv run python bench/run.py --smoke --engine clm      # README example, CLM tolerances
    uv run python bench/run.py --smoke --engine ollaya   # README example, shape only
    uv run python bench/run.py                           # questions.jsonl on clm and ollaya
    uv run python bench/run.py --engine kev-4b --questions bench/questions_ko.jsonl   # one engine, one set

Every engine speaks the same format, so one client serves all; only the base URL and model differ. Each run writes
every call to bench/runs/<set>/<engine>.jsonl (replacing that engine's earlier log when it finishes) and regenerates
bench/runs/<set>/report.md from all the logs there with bench/score.py. A run whose server goes down (MAX_DOWN
server-side failures in a row, or any in the warm-up) stops and keeps the earlier log.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, TextIO

import requests

import score

# Two Ollaya daemons serve here (README Ports): 0.7.3 and, for the models 0.7.3 cannot load, 0.18.0 with its own model
# store. Each Ollaya engine names the daemon version it needs; bench/run.py checks it and logs the tag's digest.
# A third daemon, built from Ollaya's main branch at cd1022e (no release has its decision2 layout yet), serves Decision
# 2.0; it reports the version Ollaya's CI gives a build that is not a release.
OLLAYA_MAIN = "0.0.0-dev.cd1022e"
OLLAYA_URLS = {"0.7": os.environ.get("OLLAYA_URL", "http://127.0.0.1:11435"),
               "0.18": os.environ.get("OLLAYA_018_URL", "http://127.0.0.1:11436"),
               OLLAYA_MAIN: os.environ.get("OLLAYA_MAIN_URL", "http://127.0.0.1:11437")}


def ollaya(version: str, env: str, tag: str) -> dict[str, Any]:
    """An engine served by the Ollaya `version` daemon. Ollaya answers an unpulled tag with 404 MODEL_NOT_FOUND and
    refuses a request without `model`, so the request's model pins what is measured on the shared port."""
    return {"url": OLLAYA_URLS[version], "model": os.environ.get(env, tag), "ollaya": version}


# Ollama itself (0.40.0 added `/v1/systemone` for models with the `decision` capability) serves on its default port; it
# has the same /api/version and /api/tags as Ollaya, so runtime() pins its version and the tag's digest the same way.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")


def ollama(version: str, env: str, tag: str) -> dict[str, Any]:
    """An engine served by the Ollama `version` daemon on OLLAMA_URL."""
    return {"url": OLLAMA_URL, "model": os.environ.get(env, tag), "ollama": version}


ENGINES: dict[str, dict[str, Any]] = {
    "clm": {"url": os.environ.get("CLM_URL", "http://127.0.0.1:8700"), "model": None},
    # `laya` routes by input language: Korean states get `laya:multilingual`'s answers, English ones `laya:en`'s.
    "ollaya": ollaya("0.7", "OLLAYA_MODEL", "laya"),
    # One AnyJev adapter serves both correction levels; the model field picks the level.
    "anyjev-raw": {"url": os.environ.get("ANYJEV_URL", "http://127.0.0.1:8710"), "model": "anyjev-raw"},
    "anyjev-l0": {"url": os.environ.get("ANYJEV_URL", "http://127.0.0.1:8710"), "model": "anyjev-l0"},
    "winnow": ollaya("0.7", "WINNOW_MODEL", "winnow:e4b"),
    "winnow-12b": ollaya("0.7", "WINNOW_12B_MODEL", "winnow:12b"),
    # Laya's typed-decisions fine-tune (0.766 accuracy claimed upstream, vs 0.362 for the base English
    # checkpoint on the same decisions); pulled separately, measured under its own name.
    "ollaya-td": ollaya("0.7", "OLLAYA_TD_MODEL", "laya:typed-decisions"),
    # Other Ollaya-registry decision models. `decider` is Mapika's 2B default tag; `decision` is
    # Decision 1.0 Eos; `jevk5` is alibiserikbay's JevK5 v0.3.
    "decider-2b": ollaya("0.7", "DECIDER_2B_MODEL", "decider"),
    "decider-4b": ollaya("0.7", "DECIDER_4B_MODEL", "decider:4b"),
    "decision-eos": ollaya("0.7", "DECISION_EOS_MODEL", "decision"),
    "jevk5": ollaya("0.7", "JEVK5_MODEL", "jevk5"),
    # `coba` is Ollaya's own Ettin encoders distilled from pplx-decider:flash.
    "coba-400m": ollaya("0.7", "COBA_400M_MODEL", "coba:400m"),
    "coba-1b": ollaya("0.7", "COBA_1B_MODEL", "coba:1b"),
    # `pplx-decider:flash` is Perplexity's pplx-decider-flash v1.2 (Qwen3.5-4B); `nimble:9b-v3` is Bespoke-Nimble-9B
    # v3 (Nimble-v4 is API-only, so it is not here); `sura:2b` and `sura:0.8b` are Ollaya 0.18.0's own decoder decision
    # models; `d1-omni` is Liquid AI's d1-omni-600M (text path only, ONNX). 0.7.3 cannot load any of them.
    "pplx-decider": ollaya("0.18", "PPLX_DECIDER_MODEL", "pplx-decider:flash"),
    "nimble-v3": ollaya("0.18", "NIMBLE_V3_MODEL", "nimble:9b-v3"),
    "sura-2b": ollaya("0.18", "SURA_2B_MODEL", "sura:2b"),
    "sura-0.8b": ollaya("0.18", "SURA_0_8B_MODEL", "sura:0.8b"),
    "d1-omni": ollaya("0.18", "D1_OMNI_MODEL", "d1-omni"),
}
# More Ollaya 0.18.0 library families, each in its own layout (ollaya.dev/library/<family>): Phocinae's Largha (Laya's
# network on mmBERT-small), Codekins' Arbiter (Gemma 3 4B, 24 slots: at most 16 options, scores of exactly 6 levels),
# logitlab's snap1-2b, Strands Agents' decider (Qwen3.5-2B, Gemma 4 E2B / E4B), Decision 3.0 (vLLM Semantic Router,
# five sizes), A. M. Madani's Decima encoders, Moritz Laurer's NLI zero-shot encoders, Knowledgator's GLiClass,
# Txoka's Credence (Winnow-E4B refinements), Jeb (AINode), PostHog's Jeeves (without its reasoning chain) and
# blockbrain-ai's Cygnet prompt on frozen Gemma 4 12B.
OLLAYA_018_TAGS = {
    "largha-150m": "largha:150m", "arbiter-4b": "arbiter:4b", "snap-2b": "snap:2b",
    "strands-2b": "strands-decider:2b", "strands-e2b": "strands-decider:e2b", "strands-e4b": "strands-decider:e4b",
    "d3-nano": "d3:nano", "d3-lite": "d3:lite", "d3-mini": "d3:mini", "d3-flash": "d3:flash", "d3-edge": "d3:edge",
    "decima-base": "decima:base", "decima-small": "decima:small", "decima-agent": "decima:agent",
    "nli-deberta": "nli:deberta-v3-large", "nli-modernbert": "nli:modernbert-large",
    "gliclass-large": "gliclass:large", "gliclass-v4-2b": "gliclass-v4:2b", "gliclass-v4-9b": "gliclass-v4:9b",
    "credence-e4b": "credence:e4b", "credence-e4b-cal": "credence:e4b-calibrated",
    "jeb-4b": "jeb:4b", "jeb-9b": "jeb:9b", "jeeves-9b": "jeeves:9b", "cygnet-12b": "cygnet:12b",
}
for name, tag in OLLAYA_018_TAGS.items():
    ENGINES[name] = ollaya("0.18", name.upper().replace("-", "_").replace(".", "_") + "_MODEL", tag)
ENGINES |= {
    # Decision 2.0 by the vLLM Semantic Router contributors (`decision2`), Decision 1.0 Eos's successor family. Its
    # layout (decision2-endpoint-v1) is on Ollaya's main branch only; 0.18.0 refuses it, so the main-branch daemon
    # serves it. Vega (27B) is not measured: it does not fit beside the OS here.
    "decision2-kai": ollaya(OLLAYA_MAIN, "DECISION2_KAI_MODEL", "decision2:kai"),
    "decision2-eos": ollaya(OLLAYA_MAIN, "DECISION2_EOS_MODEL", "decision2:eos"),
    "decision2-sol": ollaya(OLLAYA_MAIN, "DECISION2_SOL_MODEL", "decision2:sol"),
    "decision2-nox": ollaya(OLLAYA_MAIN, "DECISION2_NOX_MODEL", "decision2:nox"),
    "decision2-lux": ollaya(OLLAYA_MAIN, "DECISION2_LUX_MODEL", "decision2:lux"),
    # Together AI's Tev1 experimental checkpoints on Qwen3.5 (BF16), from Ollama's own library.
    "tev1-4b": ollama("0.40", "TEV1_4B_MODEL", "tev1:4b"),
    "tev1-0.8b": ollama("0.40", "TEV1_0_8B_MODEL", "tev1:0.8b"),
    "jeff": {"url": os.environ.get("JEFF_URL", "http://127.0.0.1:8765"), "model": "jeff-latest",
             "served": ("/health", ("model",), "jeff-qwen3.5-2b")},
    # Jeff-Qwen3.5-0.8B shares the port; `served` tells the checkpoints apart (`service.name` is
    # f"jeff-{base_model lower}", so Qwen/Qwen3.5-0.8B serves as jeff-qwen3.5-0.8b).
    "jeff-0.8b": {"url": os.environ.get("JEFF_URL", "http://127.0.0.1:8765"), "model": "jeff-latest",
                  "served": ("/health", ("model",), "jeff-qwen3.5-0.8b")},
}
# Kev serves one adapter at a time on one port (scripts/serve-kev.sh); `served` checks which one is up and at which
# Hub revision: Kev resolves `repo@revision` from the Hub at serve time and reports the run as it was given.
KEV_REVISIONS = {"0.8b": "bf75a6a8848ea6960ff2ed108d9ed44c2941174f", "4b": "6cfce5c2fa4b4bd64026336ab649c5ca78857d52",
                 "9b": "db029f08b290afd9fee4aa4bbcd9ae48602d1eb0"}
for size, rev in KEV_REVISIONS.items():
    ENGINES[f"kev-{size}"] = {"url": os.environ.get("KEV_URL", "http://127.0.0.1:8009"), "model": "kev-latest",
                              "served": ("/v1/models", ("models", 0, "run"), f"jaredpalmer/kev-{size}@{rev}")}
# llama-server (scripts/serve-llama.sh) serves one ggml-org decision GGUF at a time on one port and names the file and its repo
# revision in its alias; `served` checks it.
for name, alias in (("clef-flash", "Clef-Flash-Q8_0@4a7a08c"), ("clef", "Clef-Q4_K_M@5f70656"),
                    ("julia-1", "Julia-1-Q8_0@1e6b48a"), ("lev", "lev-Q8_0@2ef3b3c"),
                    ("openjev", "OpenJev-Q4_K_M@d2c376d"),
                    ("d1-2b", "d1-2B-Q8_0@4a18109"), ("d1-3b", "d1-3B-Q8_0@bb1e436"),
                    ("standardone-3b", "StandardOne-3B-Q8_0@0fd4d51"), ("standardone-8b", "StandardOne-8B-Q8_0@e3670b3")):
    ENGINES[name] = {"url": os.environ.get("LLAMA_URL", "http://127.0.0.1:8020"), "model": alias,
                     "served": ("/v1/models", ("data", 0, "id"), alias)}
# Von's /health reports only its von-sdk version, so `served` checks that; the weights' revision is pinned in
# scripts/serve-von.sh, not checked here.
# Drex v1.5 runs on Nace's llama.cpp fork (scripts/serve-drex.sh); like Clef, the alias names the GGUF and revision.
ENGINES["drex-1.5"] = {"url": os.environ.get("DREX_URL", "http://127.0.0.1:8040"), "model": "drex-v1.5-Q8_0@37c2b59",
                       "served": ("/v1/models", ("data", 0, "id"), "drex-v1.5-Q8_0@37c2b59")}
# OpenDecider-small-td runs in Ollama behind `opendecider serve` (scripts/serve-opendecider.sh); /health names the
# Ollama tag it serves.
ENGINES["opendecider-td"] = {"url": os.environ.get("OPENDECIDER_URL", "http://127.0.0.1:8050"), "model": "opendecider",
                             "served": ("/health", ("model",), "hf.co/manjunathshiva/opendecider-small-td-GGUF:Q8_0")}
# StartLux-Decision (scripts/serve-startlux.sh, MLX) and OneJev (scripts/serve-onejev.sh, qev over llama.cpp) report
# the name they were started with on /health: the model folder or GGUF file plus its repo revision.
for name, url_env, port, served_name in (
        ("startlux-4b", "STARTLUX_URL", 8060, "StartLux-Decision-v1.1-4B-Instant-MLX-8bit@56f18ac"),
        ("startlux-0.8b", "STARTLUX_URL", 8060, "StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit@f2fb585"),
        ("onejev-4b", "ONEJEV_URL", 8070, "OneJev1.6-4B.Q8_0@2b605ac")):
    ENGINES[name] = {"url": os.environ.get(url_env, f"http://127.0.0.1:{port}"), "model": served_name,
                     "served": ("/health", ("model",), served_name)}
# Jev-Style (scripts/serve-jevstyle.sh, MLX) reports the release's model id on /healthz; jev-style 0.6.3 pins each
# release's weights revision itself. Both releases share the port; measure.sh runs one at a time.
for name, served_name in (("jev-style-0.8b", "jev-style-0.8b-decision-v3"), ("jev-style-2b", "jev-style-2b-decision-v4")):
    ENGINES[name] = {"url": os.environ.get("JEVSTYLE_URL", "http://127.0.0.1:8080"), "model": served_name,
                     "served": ("/healthz", ("model",), served_name)}
# Rizzo Flow (scripts/serve-rizzo.sh, its own llama.cpp b11081 runtime) answers only for the model name it derives from
# the GGUF it loaded, and /health names that GGUF's pinned repo revision.
ENGINES["rizzo-flow-4b"] = {"url": os.environ.get("RIZZO_URL", "http://127.0.0.1:8017"), "model": "rizzo-flow-4b-q8_0",
                            "served": ("/health", ("model", "gguf_revision"), "55633c8cbd2b826bd3eefdeb05310450996649df")}
# bev-decider (scripts/serve-bev.sh) reports only its model name on /v1/models; like Von, the weights' revision is
# pinned in its serve script.
ENGINES["bev-decider"] = {"url": os.environ.get("BEV_URL", "http://127.0.0.1:8100"), "model": "bev-decider-0.4b",
                          "served": ("/v1/models", ("models", 0, "name"), "bev-decider-0.4b")}
# JEV-9B runs behind our adapter (serve/jev_server.py via scripts/serve-jev.sh), whose /health names the repo revision.
ENGINES["jev-9b"] = {"url": os.environ.get("JEV_URL", "http://127.0.0.1:8110"), "model": "JEV-9B@7ac669b",
                     "served": ("/health", ("model",), "JEV-9B@7ac669b")}
# gutsy (scripts/serve-gutsy.sh) registers the model under its GGUF and repo revision, which /v1/models reports. Its
# score answers carry the expected level as `expected` (and the argmax as `level`), not `score`.
ENGINES["gutsy-0.8b"] = {"url": os.environ.get("GUTSY_URL", "http://127.0.0.1:8120"), "model": "gutsy-0.8b-v04-q8_0@f9995fe",
                         "served": ("/v1/models", ("data", 0, "id"), "gutsy-0.8b-v04-q8_0@f9995fe"),
                         "score_key": "expected"}
# Intern-Decision runs behind serve/predict_server.py (scripts/serve-intern.sh), whose /health names the size and the
# repo revision; the three sizes share the port.
for size, served_name in (("0.8b", "Intern-Decision-0.8B@42457fa"), ("2b", "Intern-Decision-2B@85c5657"),
                          ("4b", "Intern-Decision-4B@38c9daf")):
    ENGINES[f"intern-{size}"] = {"url": os.environ.get("INTERN_URL", "http://127.0.0.1:8140"), "model": served_name,
                                 "served": ("/health", ("model",), served_name)}
# sysone-typed-decisions-0.4B runs behind the same adapter (scripts/serve-sysone.sh), /health naming its revision.
ENGINES["sysone-0.4b"] = {"url": os.environ.get("SYSONE_URL", "http://127.0.0.1:8150"),
                          "model": "sysone-typed-decisions-0.4B@5f3aa12",
                          "served": ("/health", ("model",), "sysone-typed-decisions-0.4B@5f3aa12")}
# pplx-decider-flash-v1.3 runs behind the same adapter (scripts/serve-pplx.sh), /health naming its revision.
ENGINES["pplx-decider-1.3"] = {"url": os.environ.get("PPLX_URL", "http://127.0.0.1:8160"),
                               "model": "pplx-decider-flash-v1.3@3df8d57",
                               "served": ("/health", ("model",), "pplx-decider-flash-v1.3@3df8d57")}
# OpenThai-SystemOne runs behind the same adapter (scripts/serve-openthai.sh), /health naming its revision.
ENGINES["openthai-0.8b"] = {"url": os.environ.get("OPENTHAI_URL", "http://127.0.0.1:8180"),
                            "model": "OpenThai-SystemOne@39f1067",
                            "served": ("/health", ("model",), "OpenThai-SystemOne@39f1067")}
# Wald-4B v2.1 (scripts/serve-wald.sh) reports the name it was started with (GGUF file plus revision) on /v1/models.
ENGINES["wald-4b"] = {"url": os.environ.get("WALD_URL", "http://127.0.0.1:8170"), "model": "Wald-4B-v2.1-Q8_0@7ebcb9e",
                      "served": ("/v1/models", ("data", 0, "id"), "Wald-4B-v2.1-Q8_0@7ebcb9e")}
# JevAlt's Deem-4B (scripts/serve-jevalt.sh) reports only the model name on /health; like Von, the weights' revision
# is pinned in its serve script.
ENGINES["deem-4b"] = {"url": os.environ.get("JEVALT_URL", "http://127.0.0.1:8130"), "model": "Deem-4B",
                      "served": ("/health", ("model",), "Deem-4B")}
ENGINES["von"] = {"url": os.environ.get("VON_URL", "http://127.0.0.1:8030"), "model": "von-latest",
                  "served": ("/health", ("version",), "1.3.7")}
# A bare benchmark runs the two engines that can share the machine. The others each need most of the Metal
# memory, so they are started, measured with --engine, and stopped one at a time.
DEFAULT_ENGINES = ["clm", "ollaya"]

# The example from github.com/Contrastive-LM/CLM README, with its published CLM-8B answers (RTX 4090).
README_STATE = "Customer: my invoice was charged twice and nobody answers the phone!"
README_QUESTIONS = {
    "urgency": {"type": "noul", "instructions": "Is this urgent?"},
    "department": {"type": "choice", "instructions": "Which team should handle this?",
                   "criteria": {"billing": "Charges, invoices, refunds", "technical": "Bugs and outages"}},
    "frustration": {"type": "score", "instructions": "How frustrated is the customer?",
                    "criteria": ["Calm", "Frustrated", "Very angry"]},
}

MAX_STATE_TOKENS = int(os.environ.get("MAX_MODEL_LEN", 2048))
WARMUP = 3
REPS = 3
# The published protocol (README Results): 3 timed calls per item on the hand-written 30-item sets, 1 on every other
# set. `--reps` overrides it; bench/score.py refuses a directory whose logs mix reps.
PROTOCOL_REPS = {"questions": 3, "questions_ko": 3}
# Server-side failures in a row (no connection, timeout, 5xx) after which a run stops and keeps the previous log.
MAX_DOWN = 5
# One connection for every call, so a fast engine's latency does not include a new TCP handshake each time.
SESSION = requests.Session()


class EngineError(RuntimeError):
    pass


class EngineDown(EngineError):
    """The server failed on its side (no connection, timeout, HTTP 5xx), as opposed to refusing one input (4xx) or
    answering malformed."""


def protocol_reps(path: Path) -> int:
    return PROTOCOL_REPS.get(path.stem, 1)


def ask(engine: str, state: str, questions: dict, timeout: float = 120.0) -> tuple[dict, float]:
    """POST one request; return (answers, wall-clock ms). Raises EngineDown when the server failed on its side and
    EngineError on any other failure."""
    cfg = ENGINES[engine]
    body: dict[str, Any] = {"state": state, "questions": questions}
    if cfg["model"]:
        body["model"] = cfg["model"]
    t0 = time.perf_counter()
    try:
        r = SESSION.post(f"{cfg['url']}/v1/systemone", json=body, timeout=timeout)
    except requests.RequestException as e:
        raise EngineDown(f"{engine}: cannot reach {cfg['url']}: {e}") from e
    ms = (time.perf_counter() - t0) * 1000
    if r.status_code >= 500:
        raise EngineDown(f"{engine}: HTTP {r.status_code}: {r.text[:200]}")
    if r.status_code != 200:
        raise EngineError(f"{engine}: HTTP {r.status_code}: {r.text[:200]}")
    try:
        answers = r.json()["answers"]
    except (ValueError, KeyError) as e:
        raise EngineError(f"{engine}: response has no answers: {r.text[:200]}") from e
    # An engine that names the expected level otherwise (`score_key`) gets it copied to `score`; the original stays.
    if key := cfg.get("score_key"):
        for a in answers.values() if isinstance(answers, dict) else ():
            if isinstance(a, dict) and a.get("type") == "score" and "score" not in a and key in a:
                a["score"] = a[key]
    check_shape(engine, questions, answers)
    return answers, ms


def served(engine: str) -> str | None:
    """What the engine's server says it runs, when the engine name alone does not pin it (several engines share a
    port). Raises EngineError when it is another model, so a log is never filed under the wrong name."""
    if "served" not in ENGINES[engine]:
        return None
    path, keys, want = ENGINES[engine]["served"]
    url = ENGINES[engine]["url"] + path
    try:
        got: Any = SESSION.get(url, timeout=30).json()
        for k in keys:
            got = got[k]
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as e:
        raise EngineError(f"{engine}: cannot read what {url} serves: {e}") from e
    if got != want:
        raise EngineError(f"{engine}: {url} serves {got!r}, not {want!r}; start the right model first")
    return got


def hub_revision(engine: str) -> str | None:
    """The Hub revision behind a weights-from-Hub engine, for the log header. Only Kev resolves its adapter from the
    Hub at serve time, at the revision pinned in KEV_REVISIONS (`served` checks the server got it); the llama-server
    alias already names its GGUF revision and Von's weights revision is pinned in scripts/serve-von.sh."""
    return KEV_REVISIONS.get(engine.removeprefix("kev-")) if engine.startswith("kev-") else None


def runtime(engine: str) -> dict | None:
    """For an Ollaya or Ollama engine, the daemon's version and the digest of the tag measured: a tag alone does not
    pin the weights (a later pull replaces them), and several daemon versions serve here. Raises EngineError when the
    daemon is another version than the engine needs or has not pulled the tag, before any log is replaced."""
    daemon = next((d for d in ("ollaya", "ollama") if d in ENGINES[engine]), None)
    if daemon is None:
        return None
    want, label = ENGINES[engine][daemon], daemon.capitalize()
    url, tag = ENGINES[engine]["url"], ENGINES[engine]["model"]
    name = tag if ":" in tag else f"{tag}:latest"
    try:
        version = SESSION.get(f"{url}/api/version", timeout=30).json()["version"]
        models = SESSION.get(f"{url}/api/tags", timeout=30).json()["models"]
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        raise EngineError(f"{engine}: cannot read the {label} daemon at {url}: {e}") from e
    if version != want and not version.startswith(f"{want}."):
        raise EngineError(f"{engine}: {url} runs {label} {version}, not {want}; start the right daemon (README Ports)")
    digest = next((m.get("digest") for m in models if m.get("name") == name), None)
    if digest is None:
        raise EngineError(f"{engine}: {label} {version} at {url} has no {name}; pull it first")
    return {daemon: version, "tag": name, "digest": digest}


def check_shape(engine: str, questions: dict, answers: dict) -> None:
    """Every question must come back with the value field its type promises."""
    for qid, q in questions.items():
        a = answers.get(qid)
        if not isinstance(a, dict):
            raise EngineError(f"{engine}: no answer for {qid!r}")
        kind, value = q["type"], a.get(q["type"])
        if kind == "choice":
            if not isinstance(value, str) or value not in q["criteria"]:
                raise EngineError(f"{engine}: {qid!r} chose {value!r}, not one of {list(q['criteria'])}")
            if not isinstance(a.get("probabilities"), dict):
                raise EngineError(f"{engine}: choice {qid!r} has no probabilities: {a}")
            if set(a["probabilities"]) != set(q["criteria"]):
                raise EngineError(f"{engine}: choice {qid!r} has probabilities for {sorted(a['probabilities'])}, "
                                  f"not the options {sorted(q['criteria'])}")
            for opt, p in a["probabilities"].items():
                if isinstance(p, bool) or not isinstance(p, (int, float)):
                    raise EngineError(f"{engine}: choice {qid!r} gives {opt!r} a non-numeric probability {p!r}: {a}")
                if not 0.0 <= p <= 1.0:
                    raise EngineError(f"{engine}: choice {qid!r} gives {opt!r} probability {p!r}, not in [0, 1]: {a}")
        elif isinstance(value, bool) or not isinstance(value, (int, float)):
            raise EngineError(f"{engine}: answer {qid!r} has no numeric {kind!r}: {a}")
        elif kind == "noul" and not 0.0 <= value <= 1.0:
            raise EngineError(f"{engine}: answer {qid!r} has noul {value!r}, not in [0, 1]: {a}")
        elif kind == "score" and not 0.0 <= value <= len(q["criteria"]) - 1:
            raise EngineError(f"{engine}: answer {qid!r} has score {value!r}, not in "
                              f"[0, {len(q['criteria']) - 1}]: {a}")


def smoke(engine: str) -> list[str]:
    """README example once; return failures (empty = pass)."""
    served(engine)
    answers, ms = ask(engine, README_STATE, README_QUESTIONS)
    print(f"{engine}: {ms:.1f} ms  {json.dumps(answers)}")
    if engine != "clm":
        return []  # only CLM has published reference answers
    fails = []
    dept = answers["department"]
    if dept["choice"] != "billing" or dept["probabilities"].get("billing", 0.0) < 0.85:
        fails.append(f"department: want billing >= 0.85, got {dept['choice']} {dept['probabilities']}")
    if abs(answers["urgency"]["noul"] - 0.41) > 0.10:
        fails.append(f"urgency.noul {answers['urgency']['noul']:.3f} outside 0.41 +- 0.10")
    if abs(answers["frustration"]["score"] - 1.98) > 0.20:
        fails.append(f"frustration.score {answers['frustration']['score']:.3f} outside 1.98 +- 0.20")
    return fails


def qwen_token_counter() -> Callable[[str], int]:
    from huggingface_hub import hf_hub_download
    from tokenizers import Tokenizer

    tok = Tokenizer.from_file(hf_hub_download("Qwen/Qwen3-8B", "tokenizer.json"))
    return lambda text: len(tok.encode(text).ids)


def embedded_texts(item: dict) -> list[str]:
    """What CLM sends to the encoder for each question: state, blank line, instructions (clm.schema.state_text)."""
    return [f"{item['state'].strip()}\n\n{q['instructions'].strip()}" for q in item["questions"].values()]


def render_state(v: Any, indent: int = 0) -> str:
    """A structured state as the text Kev's model reads (kev/api.py `render`): field names kept as labels in their
    order, nested objects indented, lists as "- " lines. Every engine gets this text, so a dict state reads the same
    to all of them and Kev sees what it would render itself."""
    pad = "  " * indent
    if v is None:
        return ""
    if isinstance(v, (str, int, float, bool)):
        return str(v)
    if isinstance(v, list):
        return "\n".join(f"{pad}- {render_state(x, indent + 1).lstrip()}" for x in v)
    return "\n".join(f"{pad}{k}:\n{render_state(x, indent + 1)}" if isinstance(x, (dict, list))
                     else f"{pad}{k}: {render_state(x)}" for k, x in v.items())


def load_questions(path: Path, count_tokens: Callable[[str], int]) -> list[dict]:
    """Reject over-long inputs up front: clm-serve truncates them silently (truncate_prompt_tokens), which
    would only show up as a lower score."""
    items = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if not items:
        raise SystemExit(f"{path}: no items; nothing to measure")
    for it in items:
        it["state"] = render_state(it["state"])
    no_questions = [it.get("id", "?") for it in items if not it.get("questions")]
    if no_questions:
        raise SystemExit(f"items with no questions: {no_questions}")
    too_long = [(it["id"], n) for it in items
                if (n := max(count_tokens(t) for t in embedded_texts(it))) > MAX_STATE_TOKENS]
    if too_long:
        raise SystemExit(f"inputs over {MAX_STATE_TOKENS} tokens: {too_long}")
    return items


def reversed_options(questions: dict) -> dict:
    """The same questions with every choice's options listed in reverse order."""
    return {qid: {**q, "criteria": dict(reversed(list(q["criteria"].items())))} if q["type"] == "choice" else q
            for qid, q in questions.items()}


def bench(engine: str, items: list[dict], raw: TextIO, reps: int = REPS, timeout: float = 120.0) -> int:
    """Call the engine and log every call to `raw` as one JSON line (format: bench/score.py). Return the number of
    failed calls. Scoring is bench/score.py's job; nothing here grades an answer.

    Raises EngineDown when the warm-up fails on the server's side, or MAX_DOWN calls in a row do: a dead or hung
    server would otherwise leave a log of errors in place of the previous run's."""
    errors = down = 0

    def call(kind: str, item: dict, questions: dict, rep: int | None = None) -> dict | None:
        nonlocal errors, down
        try:
            answers, ms = ask(engine, item["state"], questions, timeout=timeout)
            error, down = None, 0
        except EngineError as e:
            answers, ms, error = None, None, str(e)
            errors += 1
            down = down + 1 if isinstance(e, EngineDown) else 0
        raw.write(json.dumps({"item": item["id"], "call": kind, "rep": rep, "answers": answers, "error": error,
                              "ms": ms, "pressure": memory_pressure()}, ensure_ascii=False) + "\n")
        raw.flush()
        if down >= MAX_DOWN or (down and kind in ("cold", "warmup")):
            raise EngineDown(f"{error} ({down} server-side failures in a row)")
        return answers

    first = items[0]
    # Cold call first (CLM embeds option texts once and caches them), then warm-up calls that are not timed.
    for i in range(1 + WARMUP):
        if call("cold" if i == 0 else "warmup", first, first["questions"]) is None:
            return errors  # an engine that refuses the warm-up input (4xx) gets no numbers at all
    for it in items:
        answered = [call("timed", it, it["questions"], rep) for rep in range(reps)]
        # After the timed reps, so the extra call does not warm their cache. An item whose rep 0 failed has no
        # reference answer and is left out of order-flip, as it is left out of first-call latency.
        if answered[0] is not None and any(q["type"] == "choice" for q in it["questions"].values()):
            call("reversed", it, reversed_options(it["questions"]))
    return errors


PRESSURE = {"1": "normal", "2": "warn", "4": "critical"}


def memory_pressure() -> str:
    """macOS kernel memory pressure level, the signal the success criterion is about."""
    try:
        out = subprocess.run(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"unavailable ({e})"
    return PRESSURE.get(out, f"unknown ({out!r})")


def host() -> str:
    """Chip and memory, so a log says which machine measured it."""
    try:
        chip, mem = (subprocess.run(["sysctl", "-n", key], capture_output=True, text=True, timeout=10).stdout.strip()
                     for key in ("machdep.cpu.brand_string", "hw.memsize"))
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"unavailable ({e})"
    return f"{chip}, {int(mem) // 2**30} GB" if chip and mem.isdigit() else f"unavailable ({chip!r}, {mem!r})"


def power() -> str:
    """Power source and macOS's thermal and performance warnings (`pmset -g batt`, `pmset -g therm`), logged when a
    run starts and ends: on battery or throttled, a laptop answers slower than the latency columns assume."""
    try:
        batt, therm = (subprocess.run(["pmset", "-g", key], capture_output=True, text=True, timeout=10).stdout
                       for key in ("batt", "therm"))
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"unavailable ({e})"
    source = batt.splitlines()[0].removeprefix("Now drawing from ").strip("'") if batt.strip() else "unknown source"
    return "; ".join([source, *(line.removeprefix("Note: ").strip() for line in therm.splitlines() if line.strip())])


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def questions_label(path: Path) -> str:
    """The question set as it appears in the report header: repo-relative when inside the repo. The path is tried
    before its symlinks are followed too: a worktree links bench/data to the original checkout's."""
    root = Path(__file__).resolve().parents[1]
    for p in (path.resolve(), Path(os.path.abspath(path))):
        if p.is_relative_to(root):
            return str(p.relative_to(root))
    return str(path.resolve())


def positive_int(text: str) -> int:
    n = int(text)
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {n}")
    return n


def positive_float(text: str) -> float:
    n = float(text)
    if n <= 0:
        raise argparse.ArgumentTypeError(f"must be positive, got {n}")
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--engine", choices=sorted(ENGINES), action="append")
    ap.add_argument("--questions", type=Path, default=Path(__file__).with_name("questions.jsonl"))
    ap.add_argument("--runs", type=Path, default=Path(__file__).with_name("runs"),
                    help="raw logs go to <runs>/<questions file stem>/<engine>.jsonl")
    ap.add_argument("--reps", type=positive_int,
                    help="timed calls per item (default: the protocol's, 3 on the 30-item sets and 1 elsewhere)")
    ap.add_argument("--timeout", type=positive_float, default=120.0,
                    help="per-call HTTP timeout in seconds (CPU engines on long states need more)")
    args = ap.parse_args()
    engines = args.engine or DEFAULT_ENGINES

    if args.smoke:
        failed = False
        for engine in engines:
            try:
                fails = smoke(engine)
            except EngineError as e:
                fails = [str(e)]
            for f in fails:
                print(f"FAIL {engine}: {f}", file=sys.stderr)
            failed |= bool(fails)
        return 1 if failed else 0

    reps = args.reps or protocol_reps(args.questions)
    items = load_questions(args.questions, qwen_token_counter())
    out = args.runs / args.questions.stem
    out.mkdir(parents=True, exist_ok=True)
    try:
        for engine in engines:  # all of them before any log is replaced, and each again right before its own
            served(engine)
            runtime(engine)
    except EngineError as e:
        raise SystemExit(str(e)) from e
    errors = 0
    for engine in engines:
        try:
            identity, daemon = served(engine), runtime(engine)
        except EngineError as e:
            raise SystemExit(str(e)) from e
        header = {"set": questions_label(args.questions), "set_sha256": score.sha256(args.questions),
                  "engine": engine, "model": ENGINES[engine]["model"], "reps": reps, "warmup": WARMUP,
                  "started": now(), "host": host(), "power": power(), "served": identity,
                  "hub_revision": hub_revision(engine), "runtime": daemon}
        log = out / f"{engine}.jsonl"
        partial = log.with_suffix(".jsonl.partial")  # not *.jsonl, so bench/score.py never reads it
        with partial.open("w") as raw:
            raw.write(json.dumps({"header": header}) + "\n")
            try:
                errors += bench(engine, items, raw, reps=reps, timeout=args.timeout)
            except EngineDown as e:
                raise SystemExit(f"{e}\nstopped; {log} is left as it was, the calls so far are in {partial}") from e
            # Only a run that got here has a footer; bench/score.py refuses a log without one.
            raw.write(json.dumps({"footer": {"finished": now(), "power": power()}}) + "\n")
        partial.replace(log)  # an interrupted run leaves the previous log in place
    print(score.render(out), end="")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
