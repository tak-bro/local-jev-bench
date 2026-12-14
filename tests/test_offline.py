"""Offline checks for the scripts: no model is loaded, fake HTTP servers stand in for the engines."""

from __future__ import annotations

import io
import json
import math
import os
import socket
import stat
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))
sys.path.insert(0, str(ROOT / "tests"))
import run  # noqa: E402
import charts  # noqa: E402
import score  # noqa: E402
from standin_server import LocalHTTPServer  # noqa: E402


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class FakeServer:
    """Serves `routes[path](body) -> (status, json)` on localhost."""

    def __init__(self, routes):
        routes_ = routes

        class H(BaseHTTPRequestHandler):
            def _reply(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n)) if n else None
                status, payload = routes_[self.path](body)
                data = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = _reply

            def log_message(self, *a):
                pass

        self.httpd = LocalHTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.01},
                         daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def embed_server(vec):
    return FakeServer({
        "/v1/models": lambda _: (200, {"data": [{"id": "fake"}]}),
        "/v1/embeddings": lambda _: (200, {"data": [{"embedding": vec}]}),
    })


def sh(*args, env=None):
    return subprocess.run(["bash", *args], cwd=ROOT, capture_output=True, text=True, env=env, timeout=60)


# --- smoke-embed.sh -------------------------------------------------------------------------------

def test_smoke_embed_fails_without_server():
    assert sh("scripts/smoke-embed.sh", str(free_port())).returncode == 1


@pytest.mark.parametrize("dim", [None, "4"])
def test_smoke_embed_accepts_normalised_vector(dim):
    srv = embed_server([1 / math.sqrt(4)] * 4)
    try:
        r = sh("scripts/smoke-embed.sh", str(srv.port), *([dim] if dim else []))
    finally:
        srv.close()
    assert r.returncode == 0, r.stderr
    assert "dim=4" in r.stdout


@pytest.mark.parametrize("vec,dim,reason", [
    ([1.0] * 4, "4", "L2 norm"),          # right dimension, not normalised
    ([0.5, 0.5], None, "L2 norm"),        # no dimension given, not normalised
    ([1.0, 0.0], "4", "dimension"),
    ([], None, "empty"),
])
def test_smoke_embed_rejects_bad_vectors(vec, dim, reason):
    srv = embed_server(vec)
    try:
        r = sh("scripts/smoke-embed.sh", str(srv.port), *([dim] if dim else []))
    finally:
        srv.close()
    assert r.returncode == 1
    assert reason in r.stderr


# --- serve scripts --------------------------------------------------------------------------------

def fake_on_path(tmp_path, *names) -> dict:
    """Env with stand-ins for `names` that exit 99: if a port check ever falls through, no real model gets loaded."""
    for name in names:
        p = tmp_path / name
        p.write_text("#!/bin/sh\nexit 99\n")
        p.chmod(p.stat().st_mode | stat.S_IEXEC)
    return {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}


@pytest.mark.parametrize("script,args", [
    ("scripts/serve-embed.sh", ["m", "{port}", "n"]),
    ("scripts/serve-clm.sh", []),
    ("scripts/serve-anyjev.sh", []),
    ("scripts/serve-kev.sh", []),
    ("scripts/serve-jeff.sh", []),
    ("scripts/serve-llama.sh", ["clef-flash"]),
    ("scripts/serve-von.sh", []),
    ("scripts/serve-startlux.sh", []),
    ("scripts/serve-onejev.sh", []),
    ("scripts/serve-jevstyle.sh", ["0.8b"]),
    ("scripts/serve-rizzo.sh", []),
    ("scripts/serve-bev.sh", []),
    ("scripts/serve-jev.sh", []),
    ("scripts/serve-llama.sh", ["d1-2b"]),
    ("scripts/serve-startlux.sh", ["0.8b"]),
    ("scripts/serve-gutsy.sh", []),
    ("scripts/serve-jevalt.sh", []),
    ("scripts/serve-intern.sh", ["4b"]),
    ("scripts/serve-sysone.sh", []),
    ("scripts/serve-pplx.sh", []),
])
def test_serve_refuses_busy_port(tmp_path, script, args):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))  # never the real :8700 — clm-serve may be up while tests run
        s.listen()
        port = s.getsockname()[1]
        env = {**fake_on_path(tmp_path, "vllm", "uv"), "CLM_PORT": str(port), "ANYJEV_PORT": str(port),
               "KEV_PORT": str(port), "JEFF_PORT": str(port), "LLAMA_PORT": str(port),
               "VON_PORT": str(port), "STARTLUX_PORT": str(port), "ONEJEV_PORT": str(port),
               "JEVSTYLE_PORT": str(port), "RIZZO_PORT": str(port), "BEV_PORT": str(port),
               "JEV_PORT": str(port), "GUTSY_PORT": str(port), "JEVALT_PORT": str(port), "INTERN_PORT": str(port),
               "SYSONE_PORT": str(port), "PPLX_PORT": str(port)}
        r = sh(script, *[a.format(port=port) for a in args], env=env)
    assert r.returncode == 1, (r.returncode, r.stderr)
    assert "already in use" in r.stderr


def test_serve_accepts_a_port_in_time_wait(tmp_path):
    # A server stopped right after answering leaves TIME_WAIT sockets on its port; restarting it must not fail.
    with socket.socket() as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen()
        port = srv.getsockname()[1]
        client = socket.create_connection(("127.0.0.1", port))
        conn, _ = srv.accept()
        conn.close()  # the server side closes first, so its end of the port sits in TIME_WAIT
        client.close()
    r = sh("scripts/serve-anyjev.sh", env={**fake_on_path(tmp_path, "uv"), "ANYJEV_PORT": str(port)})
    assert "already in use" not in r.stderr
    assert r.returncode == 99  # reached the (stubbed) server


def test_serve_refuses_a_bound_port_that_is_not_listening(tmp_path):
    # vLLM binds before it listens; a hung one holds the port that way.
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", 0))
        r = sh("scripts/serve-anyjev.sh", env={**fake_on_path(tmp_path, "uv"), "ANYJEV_PORT": str(s.getsockname()[1])})
    assert r.returncode == 1 and "already in use" in r.stderr


def test_serve_refuses_a_port_listening_on_all_interfaces(tmp_path):
    # A stale server on 0.0.0.0 still answers 127.0.0.1, even though SO_REUSEADDR lets 127.0.0.1 bind beside it.
    with socket.socket() as s:
        s.bind(("0.0.0.0", 0))
        s.listen()
        r = sh("scripts/serve-anyjev.sh", env={**fake_on_path(tmp_path, "uv"), "ANYJEV_PORT": str(s.getsockname()[1])})
    assert r.returncode == 1 and "already in use" in r.stderr


def test_serve_jeff_needs_a_checkpoint(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    r = sh("scripts/serve-jeff.sh", env={**fake_on_path(tmp_path, "uvx"), "JEFF_PORT": str(port),
                                         "JEFF_DIR": str(tmp_path / "nope")})
    assert r.returncode == 1 and "no Jeff checkpoint" in r.stderr


def test_serve_jeff_refuses_another_commit(tmp_path):
    jeff = tmp_path / "jeff"
    (jeff / "checkpoints" / "jeff-2b").mkdir(parents=True)
    (jeff / "checkpoints" / "jeff-2b" / "config.json").write_text("{}")
    git = lambda *a: subprocess.run(["git", "-C", str(jeff), *a], check=True, capture_output=True)  # noqa: E731
    git("init", "-q")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "other")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    r = sh("scripts/serve-jeff.sh", env={**fake_on_path(tmp_path, "uvx"), "JEFF_PORT": str(port), "JEFF_DIR": str(jeff)})
    assert r.returncode == 1 and "f067882" in r.stderr


@pytest.mark.parametrize("engine", ["clef-flash", "clef", "julia-1", "lev", "openjev", "d1-2b", "d1-3b",
                                    "standardone-3b", "standardone-8b"])
def test_serve_llama_alias_is_what_the_bench_expects(engine):
    # The alias pins the GGUF file and revision; bench/run.py checks /v1/models against the same string.
    r = sh("scripts/serve-llama.sh", "--print-alias", engine)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == run.ENGINES[engine]["model"] == run.ENGINES[engine]["served"][2]


def test_clef_and_clef_flash_refuse_each_other(monkeypatch):
    # Both share llama-server's port; the alias tells which GGUF is loaded.
    srv = FakeServer({"/v1/models": lambda _: (200, {"data": [{"id": "Clef-Flash-Q8_0@4a7a08c"}]})})
    monkeypatch.setitem(run.ENGINES, "clef", {**run.ENGINES["clef"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match="Clef-Flash-Q8_0@4a7a08c.*Clef-Q4_K_M@5f70656"):
            run.served("clef")
    finally:
        srv.close()


def test_serve_von_pins_the_version_the_bench_expects():
    pinned = [line.split("=", 1)[1] for line in (ROOT / "scripts/serve-von.sh").read_text().splitlines()
              if line.startswith("sdk=")]
    assert pinned == [run.ENGINES["von"]["served"][2]]


def test_serve_llama_refuses_an_unknown_engine():
    r = sh("scripts/serve-llama.sh", "kev-4b")
    assert r.returncode == 2 and "unknown engine" in r.stderr


def test_serve_llama_refuses_another_build(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    fake = tmp_path / "llama-server"
    fake.write_text("#!/bin/sh\necho 'version: 0.5.0 (build 11146, commit 7fe450e19)' >&2\nexit 0\n")
    fake.chmod(0o755)
    r = sh("scripts/serve-llama.sh", "clef-flash",
           env={**fake_on_path(tmp_path, "uv"), "LLAMA_PORT": str(port), "LLAMA_SERVER": str(fake)})
    assert r.returncode == 1 and "11403" in r.stderr


def test_serve_kev_needs_a_checkout(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    r = sh("scripts/serve-kev.sh", env={**fake_on_path(tmp_path, "uv"), "KEV_PORT": str(port),
                                        "KEV_DIR": str(tmp_path / "nope")})
    assert r.returncode == 1 and "no Kev checkout" in r.stderr


# --- run.py ---------------------------------------------------------------------------------------

def systemone_server(status_for=lambda body: 200):
    def handle(body):
        st = status_for(body)
        if st != 200:
            return st, {"detail": "boom"}
        answers = {}
        for qid, q in body["questions"].items():
            if q["type"] == "noul":
                answers[qid] = {"type": "noul", "noul": 0.9}
            elif q["type"] == "choice":
                first = next(iter(q["criteria"]))
                answers[qid] = {"type": "choice", "choice": first, "confidence": 0.9,
                                "probabilities": {k: 0.9 if k == first else 0.1 / (len(q["criteria"]) - 1)
                                                  for k in q["criteria"]}}
            else:
                answers[qid] = {"type": "score", "score": 1.0, "confidence": 0.9, "probabilities": {}}
        return 200, {"answers": answers}
    return FakeServer({"/v1/systemone": handle})


@pytest.fixture
def engine(monkeypatch):
    def point(port):
        monkeypatch.setitem(run.ENGINES, "fake", {"url": f"http://127.0.0.1:{port}", "model": None})
        return "fake"
    return point


def test_ask_raises_when_engine_is_down(engine):
    with pytest.raises(run.EngineError):
        run.ask(engine(free_port()), "s", run.README_QUESTIONS, timeout=5)


def test_ask_rejects_missing_answer_field(engine):
    srv = FakeServer({"/v1/systemone": lambda b: (200, {"answers": {"urgency": {"type": "noul"}}})})
    try:
        with pytest.raises(run.EngineError):
            run.ask(engine(srv.port), "s", run.README_QUESTIONS)
    finally:
        srv.close()


@pytest.mark.parametrize("answers", [
    {"urgency": {"type": "noul", "noul": "0.4"}},                       # number sent as a string
    {"urgency": {"type": "noul", "noul": True}},
    {"department": {"type": "choice", "choice": "billing"}},           # no probabilities
    {"department": {"type": "choice", "choice": "billing", "probabilities": {"billing": 1.0}}},  # an option missing
    {"department": {"type": "choice", "choice": "billing",                                       # an extra option
                    "probabilities": {"billing": 0.8, "technical": 0.1, "other": 0.1}}},
    {"urgency": {"type": "noul", "noul": 1.5}},                                       # above 1
    {"urgency": {"type": "noul", "noul": -0.1}},                                      # below 0
    {"department": {"type": "choice", "choice": "billing",                            # probabilities out of range
                    "probabilities": {"billing": 99.0, "technical": -98.0}}},
    {"department": {"type": "choice", "choice": "billing",                            # probability sent as a string
                    "probabilities": {"billing": "0.8", "technical": "0.2"}}},
    {"frustration": {"type": "score", "score": 5.0}},                                 # past the top level
    {"frustration": {"type": "score", "score": -0.1}},                                # below the bottom level
    {"frustration": {"type": "score", "score": float("nan")}},                        # not a number at all
    {"urgency": {"type": "noul", "noul": float("nan")}},
    {"urgency": {"type": "noul", "noul": float("inf")}},
    {"department": {"type": "choice", "choice": "billing",                            # probability NaN
                    "probabilities": {"billing": float("nan"), "technical": 0.5}}},
])
def test_ask_rejects_wrongly_typed_answers(engine, answers):
    qs = {k: run.README_QUESTIONS[k] for k in answers}
    srv = FakeServer({"/v1/systemone": lambda b: (200, {"answers": answers})})
    try:
        with pytest.raises(run.EngineError):
            run.ask(engine(srv.port), "s", qs)
    finally:
        srv.close()


def test_smoke_cli_exits_1_when_engine_down():
    env = {**os.environ, "CLM_URL": f"http://127.0.0.1:{free_port()}"}
    r = subprocess.run([sys.executable, "bench/run.py", "--smoke", "--engine", "clm"],
                       cwd=ROOT, capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 1


ITEMS = [{"id": f"i{i}", "state": f"state {i}",
          "questions": {"u": {"type": "noul", "instructions": "?"}}, "expected": {"u": True}} for i in range(4)]


def bench_records(engine, items, **kw) -> tuple[int, list[dict]]:
    raw = io.StringIO()
    errors = run.bench(engine, items, raw, **kw)
    return errors, [json.loads(line) for line in raw.getvalue().splitlines()]


def test_bench_logs_every_call(engine):
    srv = systemone_server()
    try:
        errors, recs = bench_records(engine(srv.port), ITEMS)
    finally:
        srv.close()
    assert errors == 0
    assert [r["call"] for r in recs[:1 + run.WARMUP]] == ["cold"] + ["warmup"] * run.WARMUP
    timed = [r for r in recs if r["call"] == "timed"]
    assert [(r["item"], r["rep"]) for r in timed] == [(it["id"], rep) for it in ITEMS for rep in range(run.REPS)]
    assert all(r["answers"]["u"]["noul"] == 0.9 and r["error"] is None and r["ms"] > 0 for r in timed)
    assert all(r["pressure"] for r in recs)
    assert len(recs) == 1 + run.WARMUP + len(ITEMS) * run.REPS  # no choice questions, so no reversed calls


def test_bench_reps(engine):
    srv = systemone_server()
    try:
        _, recs = bench_records(engine(srv.port), ITEMS, reps=1)
    finally:
        srv.close()
    assert {r["rep"] for r in recs if r["call"] == "timed"} == {0}


def test_bench_forwards_timeout_to_ask(engine, monkeypatch):
    seen = []

    def fake_ask(e, state, questions, timeout=120.0):
        seen.append(timeout)
        return ({"u": {"type": "noul", "noul": 0.9}}, 1.0)

    monkeypatch.setattr(run, "ask", fake_ask)
    errors, _ = bench_records(engine(free_port()), ITEMS, timeout=300)
    assert errors == 0
    assert seen and set(seen) == {300}


def test_timeout_not_positive_is_refused(monkeypatch, tmp_path):
    # --runs points away from bench/: if the check ever lapses, main() runs and must not overwrite real logs
    monkeypatch.setattr(run, "bench", lambda engine, items, raw, reps, timeout: 0)
    monkeypatch.setattr(run, "load_questions", lambda path, count: ITEMS)
    monkeypatch.setattr(run, "qwen_token_counter", lambda: len)
    monkeypatch.setattr(sys, "argv", ["run.py", "--engine", "kev-4b", "--timeout", "0", "--runs", str(tmp_path)])
    with pytest.raises(SystemExit) as e:
        run.main()
    assert e.value.code == 2  # argparse usage error


def test_reps_below_one_is_refused(monkeypatch, tmp_path):
    # --runs points away from bench/: if the check ever lapses, main() runs and must not overwrite real logs
    monkeypatch.setattr(run, "bench", lambda engine, items, raw, reps, timeout: 0)
    monkeypatch.setattr(run, "load_questions", lambda path, count: ITEMS)
    monkeypatch.setattr(run, "qwen_token_counter", lambda: len)
    monkeypatch.setattr(sys, "argv", ["run.py", "--engine", "kev-4b", "--reps", "0", "--runs", str(tmp_path)])
    with pytest.raises(SystemExit) as e:
        run.main()
    assert e.value.code == 2  # argparse usage error


def test_bench_errors_are_logged_without_answers(engine):
    srv = systemone_server(lambda body: 500 if body["state"] == "state 2" else 200)
    try:
        errors, recs = bench_records(engine(srv.port), ITEMS)
    finally:
        srv.close()
    failed = [r for r in recs if r["error"]]
    assert errors == len(failed) == run.REPS
    assert all(r["item"] == "i2" and r["answers"] is None and r["ms"] is None for r in failed)


def test_bench_stops_when_the_cold_call_is_refused(engine):
    srv = systemone_server(lambda body: 422)
    try:
        errors, recs = bench_records(engine(srv.port), ITEMS)
    finally:
        srv.close()
    assert errors == 1 and [r["call"] for r in recs] == ["cold"]  # an engine that refuses its warm-up gets no numbers


def test_bench_raises_when_the_server_is_down_at_the_cold_call(engine):
    raw = io.StringIO()
    with pytest.raises(run.EngineDown, match="cannot reach"):
        run.bench(engine(free_port()), ITEMS, raw)
    assert [json.loads(line)["call"] for line in raw.getvalue().splitlines()] == ["cold"]


def test_bench_raises_after_max_down_server_failures_in_a_row(engine):
    calls = iter(range(10_000))
    srv = systemone_server(lambda body: 200 if next(calls) <= run.WARMUP else 503)  # dies after the warm-up
    raw = io.StringIO()
    try:
        with pytest.raises(run.EngineDown, match=f"{run.MAX_DOWN} server-side failures in a row"):
            run.bench(engine(srv.port), ITEMS, raw)
    finally:
        srv.close()
    recs = [json.loads(line) for line in raw.getvalue().splitlines()]
    assert len([r for r in recs if r["error"]]) == run.MAX_DOWN


def test_refusals_do_not_count_as_the_server_going_down(engine):
    # A 4xx refuses one input (JevK5's TOO_MANY_OPTIONS, Ollaya's STATE_TRUNCATED); it is logged as a failed call.
    srv = systemone_server(lambda body: 422 if body["state"] != "state 0" else 200)
    try:
        errors, _ = bench_records(engine(srv.port), ITEMS)
    finally:
        srv.close()
    assert errors == (len(ITEMS) - 1) * run.REPS


def test_load_questions_rejects_an_empty_file(tmp_path):
    p = tmp_path / "q.jsonl"
    p.write_text("")
    with pytest.raises(SystemExit, match="no items"):
        run.load_questions(p, len)
    p.write_text("\n   \n")
    with pytest.raises(SystemExit, match="no items"):
        run.load_questions(p, len)


def test_load_questions_rejects_an_item_without_questions(tmp_path):
    p = tmp_path / "q.jsonl"
    p.write_text(json.dumps({"id": "x", "state": "hi", "questions": {}}) + "\n")
    with pytest.raises(SystemExit, match="x"):
        run.load_questions(p, len)


def test_load_questions_rejects_long_state(tmp_path):
    p = tmp_path / "q.jsonl"
    p.write_text("\n".join(json.dumps(it) for it in ITEMS))
    with pytest.raises(SystemExit, match="i3"):
        run.load_questions(p, lambda text: 10_000 if text.startswith("state 3") else 5)


def test_structured_state_goes_out_as_the_text_kev_renders(tmp_path):
    # kev/api.py render(): field names kept as labels, in their order; nested objects indented, lists as "- " lines.
    # Kev feeds a dict state to its model that way, so every engine gets the same text Kev reads.
    state = {"b": "é", "a": 1, "case": {"x": True, "items": ["one", {"k": "v"}]}, "none": None}
    p = tmp_path / "q.jsonl"
    p.write_text(json.dumps({**ITEMS[0], "state": state}) + "\n")
    (item,) = run.load_questions(p, len)
    assert item["state"] == "b: é\na: 1\ncase:\n  x: True\n  items:\n    - one\n    - k: v\nnone: "


def test_token_guard_counts_state_plus_instructions():
    from clm.schema import state_text
    it = {"state": " s ", "questions": {"a": {"type": "noul", "instructions": " long question "}}}
    assert run.embedded_texts(it) == [state_text(" s ", " long question ")]


def test_qwen_token_counter_counts_with_a_local_tokenizer(monkeypatch, tmp_path):
    from tokenizers import Tokenizer
    from tokenizers.models import WordLevel
    from tokenizers.pre_tokenizers import Whitespace

    import huggingface_hub

    tok = Tokenizer(WordLevel(vocab={"hello": 0, "world": 1, "[UNK]": 2}, unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    path = tmp_path / "tokenizer.json"
    tok.save(str(path))
    seen = []
    def fake_download(*a, **k):
        seen.append((a, k))
        return str(path)
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", fake_download)
    count = run.qwen_token_counter()
    assert seen and seen[0][0][:2] == ("Qwen/Qwen3-8B", "tokenizer.json")
    assert count("hello world") == 2
    assert count("") == 0


def test_shipped_questions_are_well_formed():
    items = run.load_questions(ROOT / "bench" / "questions.jsonl", lambda text: len(text.split()))
    assert len(items) == 30
    for it in items:
        assert set(it["expected"]) <= set(it["questions"])
        for qid, want in it["expected"].items():
            q = it["questions"][qid]
            if q["type"] == "choice":
                assert want in q["criteria"]
            if q["type"] == "score":
                assert 0 <= want < len(q["criteria"])


CHOICE_ITEMS = [{"id": f"c{i}", "state": f"state {i}",
                 "questions": {"u": {"type": "noul", "instructions": "?"},
                               "d": {"type": "choice", "instructions": "?", "criteria": {"a": "A", "b": "B"}}},
                 "expected": {"u": True, "d": "a"}} for i in range(4)]


def test_reversed_call_follows_the_timed_reps(engine):
    srv = systemone_server()  # always picks the first listed option
    try:
        _, recs = bench_records(engine(srv.port), CHOICE_ITEMS)
    finally:
        srv.close()
    per_item = [r["call"] for r in recs if r["item"] == "c1"]
    assert per_item == ["timed"] * run.REPS + ["reversed"]
    rev = next(r for r in recs if r["item"] == "c1" and r["call"] == "reversed")
    assert rev["answers"]["d"]["choice"] == "b"  # the options went out reversed


def test_no_reversed_call_after_a_failed_rep_0(engine):
    fail_rep_0 = iter([500])  # the warm-up only calls state 0, so state 1's first call is its rep 0
    srv = systemone_server(lambda body: next(fail_rep_0, 200) if body["state"] == "state 1" else 200)
    try:
        _, recs = bench_records(engine(srv.port), CHOICE_ITEMS)
    finally:
        srv.close()
    assert [r["call"] for r in recs if r["item"] == "c1"] == ["timed"] * run.REPS  # no reference answer to flip


def run_main(monkeypatch, tmp_path, *argv) -> int:
    monkeypatch.setattr(run, "qwen_token_counter", lambda: len)
    monkeypatch.setattr(sys, "argv", ["run.py", "--runs", str(tmp_path / "runs"), *argv])
    return run.main()


def test_main_writes_raw_log_and_report(engine, monkeypatch, tmp_path):
    qs = tmp_path / "set.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in CHOICE_ITEMS))
    srv = systemone_server()
    try:
        name = engine(srv.port)
        assert run_main(monkeypatch, tmp_path, "--engine", name, "--questions", str(qs), "--reps", "1") == 0
    finally:
        srv.close()
    d = tmp_path / "runs" / "set"
    lines = [json.loads(line) for line in (d / f"{name}.jsonl").read_text().splitlines()]
    header = lines[0]["header"]
    assert "finished" in lines[-1]["footer"]
    assert header["set"] == str(qs) and header["reps"] == 1 and header["engine"] == name
    assert header["set_sha256"] == score.sha256(qs)
    assert f"| {name} |" in (d / "report.md").read_text()


def test_main_exits_1_on_engine_errors(engine, monkeypatch, tmp_path):
    qs = tmp_path / "set.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in ITEMS))
    srv = systemone_server(lambda body: 422 if body["state"] == "state 2" else 200)
    try:
        assert run_main(monkeypatch, tmp_path, "--engine", engine(srv.port), "--questions", str(qs)) == 1
    finally:
        srv.close()


def test_a_server_that_goes_down_keeps_the_previous_log(engine, monkeypatch, tmp_path):
    qs = tmp_path / "set.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in ITEMS))
    name = engine(free_port())
    old = tmp_path / "runs" / "set" / f"{name}.jsonl"
    old.parent.mkdir(parents=True)
    old.write_text("previous run\n")
    with pytest.raises(SystemExit, match="left as it was"):
        run_main(monkeypatch, tmp_path, "--engine", name, "--questions", str(qs))
    assert old.read_text() == "previous run\n"
    assert old.with_suffix(".jsonl.partial").exists()


@pytest.mark.parametrize("stem, reps", [("questions", 3), ("questions_ko", 3), ("transfer-v4", 1), ("set", 1)])
def test_reps_default_to_the_protocol(engine, monkeypatch, tmp_path, stem, reps):
    qs = tmp_path / f"{stem}.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in ITEMS))
    srv = systemone_server()
    try:
        name = engine(srv.port)
        assert run_main(monkeypatch, tmp_path, "--engine", name, "--questions", str(qs)) == 0
    finally:
        srv.close()
    lines = (tmp_path / "runs" / stem / f"{name}.jsonl").read_text().splitlines()
    assert json.loads(lines[0])["header"]["reps"] == reps
    assert "power" in json.loads(lines[0])["header"] and "power" in json.loads(lines[-1])["footer"]


def ollaya_daemon(version="0.7.3", tags=("winnow:e4b",)):
    return FakeServer({"/api/version": lambda _: (200, {"version": version}),
                       "/api/tags": lambda _: (200, {"models": [{"name": t, "digest": f"sha-{t}"} for t in tags]})})


def test_runtime_logs_the_ollaya_version_and_digest(monkeypatch):
    srv = ollaya_daemon(tags=("winnow:e4b", "laya:latest"))
    try:
        for name in ("winnow", "ollaya"):
            monkeypatch.setitem(run.ENGINES, name, {**run.ENGINES[name], "url": f"http://127.0.0.1:{srv.port}"})
        assert run.runtime("winnow") == {"ollaya": "0.7.3", "tag": "winnow:e4b", "digest": "sha-winnow:e4b"}
        assert run.runtime("ollaya")["tag"] == "laya:latest"  # a bare tag is :latest
    finally:
        srv.close()
    assert run.runtime("kev-4b") is None


def test_runtime_logs_the_ollama_version_and_digest(monkeypatch):
    srv = ollaya_daemon(version="0.40.21", tags=("tev1:4b",))
    try:
        monkeypatch.setitem(run.ENGINES, "tev1-4b", {**run.ENGINES["tev1-4b"], "url": f"http://127.0.0.1:{srv.port}"})
        assert run.runtime("tev1-4b") == {"ollama": "0.40.21", "tag": "tev1:4b", "digest": "sha-tev1:4b"}
    finally:
        srv.close()


def test_runtime_refuses_another_ollama_version(monkeypatch):
    srv = ollaya_daemon(version="0.39.2", tags=("tev1:4b",))
    monkeypatch.setitem(run.ENGINES, "tev1-4b", {**run.ENGINES["tev1-4b"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match="runs Ollama 0.39.2, not 0.40"):
            run.runtime("tev1-4b")
    finally:
        srv.close()


def test_score_key_fills_the_score_and_keeps_the_original(monkeypatch):
    # gutsy names the expected level `expected`; the bench reads `score`.
    srv = FakeServer({"/v1/systemone": lambda _: (200, {"answers": {"s": {
        "type": "score", "level": "1", "expected": 1.25, "probabilities": {"0": 0.1, "1": 0.55, "2": 0.35}}}})})
    monkeypatch.setitem(run.ENGINES, "gutsy-0.8b", {**run.ENGINES["gutsy-0.8b"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        answers, _ = run.ask("gutsy-0.8b", "s", {"s": {"type": "score", "instructions": "?", "criteria": ["a", "b", "c"]}})
    finally:
        srv.close()
    assert answers["s"]["score"] == answers["s"]["expected"] == 1.25


def test_measure_knows_every_ollaya_018_engine():
    # scripts/measure.sh keeps its own copy of OLLAYA_018_TAGS; the two must agree.
    text = (ROOT / "scripts" / "measure.sh").read_text()
    block = text.split('ollaya_018_tags="', 1)[1].split('"', 1)[0]
    assert dict(pair.split("=", 1) for pair in block.split()) == run.OLLAYA_018_TAGS


@pytest.mark.parametrize("name, version, tags, match", [
    ("sura-2b", "0.7.3", ("sura:2b",), "runs Ollaya 0.7.3, not 0.18"),   # 0.7.3 cannot load it
    ("winnow", "0.18.0", ("winnow:e4b",), "runs Ollaya 0.18.0, not 0.7"),
    ("winnow", "0.7.3", ("winnow:12b",), "has no winnow:e4b"),
])
def test_runtime_refuses_the_wrong_daemon_or_a_missing_tag(monkeypatch, name, version, tags, match):
    srv = ollaya_daemon(version, tags)
    monkeypatch.setitem(run.ENGINES, name, {**run.ENGINES[name], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match=match):
            run.runtime(name)
    finally:
        srv.close()


def test_power_names_the_source_and_thermal_notes(monkeypatch):
    out = {"batt": "Now drawing from 'Battery Power'\n -InternalBattery-0\t80%\n",
           "therm": "Note: No thermal warning level has been recorded\nCPU_Speed_Limit = 70\n"}
    monkeypatch.setattr(run.subprocess, "run",
                        lambda argv, **k: subprocess.CompletedProcess(argv, 0, out[argv[-1]], ""))
    assert run.power() == "Battery Power; No thermal warning level has been recorded; CPU_Speed_Limit = 70"


def test_bare_bench_runs_only_the_original_engines(monkeypatch, tmp_path):
    benched = []
    monkeypatch.setattr(run, "load_questions", lambda path, count: ITEMS)
    monkeypatch.setattr(run, "bench", lambda engine, items, raw, reps, timeout: benched.append(engine) or 0)
    monkeypatch.setattr(run, "runtime", lambda engine: None)  # no Ollaya daemon here
    monkeypatch.setattr(run.score, "render", lambda d: "")
    run_main(monkeypatch, tmp_path)
    assert benched == ["clm", "ollaya"]  # new engines are measured one at a time, by name


@pytest.mark.parametrize("name, model", [("anyjev-raw", "anyjev-raw"), ("anyjev-l0", "anyjev-l0"),
                                         ("kev-0.8b", "kev-latest"), ("kev-4b", "kev-latest"), ("kev-9b", "kev-latest"),
                                         ("winnow", "winnow:e4b"), ("winnow-12b", "winnow:12b"),
                                         ("ollaya-td", "laya:typed-decisions"),
                                         ("decider-2b", "decider"), ("decider-4b", "decider:4b"),
                                         ("decision-eos", "decision"), ("jevk5", "jevk5"),
                                         ("pplx-decider", "pplx-decider:flash"), ("coba-400m", "coba:400m"),
                                         ("coba-1b", "coba:1b"), ("nimble-v3", "nimble:9b-v3"),
                                         ("sura-2b", "sura:2b"), ("sura-0.8b", "sura:0.8b"), ("d1-omni", "d1-omni"),
                                         ("jeff", "jeff-latest"), ("jeff-0.8b", "jeff-latest"),
                                         ("clef-flash", "Clef-Flash-Q8_0@4a7a08c"), ("clef", "Clef-Q4_K_M@5f70656"), ("drex-1.5", "drex-v1.5-Q8_0@37c2b59"),
                                         ("julia-1", "Julia-1-Q8_0@1e6b48a"), ("lev", "lev-Q8_0@2ef3b3c"),
                                         ("openjev", "OpenJev-Q4_K_M@d2c376d"),
                                         ("opendecider-td", "opendecider"),
                                         ("startlux-4b", "StartLux-Decision-v1.1-4B-Instant-MLX-8bit@56f18ac"),
                                         ("onejev-4b", "OneJev1.6-4B.Q8_0@2b605ac"),
                                         ("jev-style-0.8b", "jev-style-0.8b-decision-v3"),
                                         ("jev-style-2b", "jev-style-2b-decision-v4"),
                                         ("rizzo-flow-4b", "rizzo-flow-4b-q8_0"),
                                         ("von", "von-latest"), ("bev-decider", "bev-decider-0.4b"),
                                         ("jev-9b", "JEV-9B@7ac669b"),
                                         ("tev1-4b", "tev1:4b"), ("tev1-0.8b", "tev1:0.8b"),
                                         ("strands-2b", "strands-decider:2b"), ("d3-flash", "d3:flash"),
                                         ("credence-e4b-cal", "credence:e4b-calibrated"),
                                         ("d1-2b", "d1-2B-Q8_0@4a18109"), ("standardone-8b", "StandardOne-8B-Q8_0@e3670b3"),
                                         ("startlux-0.8b", "StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit@f2fb585"),
                                         ("gutsy-0.8b", "gutsy-0.8b-v04-q8_0@f9995fe"), ("deem-4b", "Deem-4B"),
                                         ("intern-4b", "Intern-Decision-4B@38c9daf"),
                                         ("sysone-0.4b", "sysone-typed-decisions-0.4B@5f3aa12"),
                                         ("pplx-decider-1.3", "pplx-decider-flash-v1.3@3df8d57")])
def test_new_engines_send_their_model(monkeypatch, name, model):
    seen = []
    def handle(body):
        seen.append(body.get("model"))
        return 200, {"answers": {"u": {"type": "noul", "noul": 0.9}}}
    srv = FakeServer({"/v1/systemone": handle})
    monkeypatch.setitem(run.ENGINES, name, {**run.ENGINES[name], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        run.ask(name, "s", {"u": {"type": "noul", "instructions": "?"}})
    finally:
        srv.close()
    assert seen == [model]


@pytest.mark.parametrize("name, route, body", [
    ("kev-9b", "/v1/models", {"models": [{"name": "kev-latest",
                                          "run": "jaredpalmer/kev-9b@db029f08b290afd9fee4aa4bbcd9ae48602d1eb0"}]}),
    ("jeff", "/health", {"status": "ready", "model": "jeff-qwen3.5-2b"}),
    ("jeff-0.8b", "/health", {"status": "ready", "model": "jeff-qwen3.5-0.8b"}),
    ("clef-flash", "/v1/models", {"object": "list", "data": [{"id": "Clef-Flash-Q8_0@4a7a08c"}]}),
    ("clef", "/v1/models", {"object": "list", "data": [{"id": "Clef-Q4_K_M@5f70656"}]}),
    ("lev", "/v1/models", {"object": "list", "data": [{"id": "lev-Q8_0@2ef3b3c"}]}),
    ("von", "/health", {"status": "ok", "version": "1.3.7", "engine": "von-1.3"}),
    ("startlux-4b", "/health", {"status": "ok", "model": "StartLux-Decision-v1.1-4B-Instant-MLX-8bit@56f18ac",
                                "kind": "instant"}),
    ("onejev-4b", "/health", {"status": "ok", "model": "OneJev1.6-4B.Q8_0@2b605ac", "fork_mode": "sequential"}),
    ("jev-style-0.8b", "/healthz", {"status": "ok", "model": "jev-style-0.8b-decision-v3", "backend": "mlx"}),
    ("jev-style-2b", "/healthz", {"status": "ok", "model": "jev-style-2b-decision-v4", "backend": "mlx"}),
    ("rizzo-flow-4b", "/health", {"status": "ready", "model": {"source": "XHToken/Spark-X2.5-4B", "precision": "q8_0",
                                  "gguf_revision": "55633c8cbd2b826bd3eefdeb05310450996649df"}}),
    ("bev-decider", "/v1/models", {"models": [{"name": "bev-decider-0.4b", "source": "/snap", "device": "mps"}]}),
    ("jev-9b", "/health", {"status": "ok", "model": "JEV-9B@7ac669b"}),
    ("gutsy-0.8b", "/v1/models", {"data": [{"id": "gutsy-0.8b-v04-q8_0@f9995fe", "default": True}]}),
    ("deem-4b", "/health", {"status": "ok", "model": "Deem-4B", "backend": "llama.cpp"}),
    ("intern-2b", "/health", {"status": "ok", "model": "Intern-Decision-2B@85c5657"}),
    ("sysone-0.4b", "/health", {"status": "ok", "model": "sysone-typed-decisions-0.4B@5f3aa12"}),
    ("pplx-decider-1.3", "/health", {"status": "ok", "model": "pplx-decider-flash-v1.3@3df8d57"}),
])
def test_served_identity_matches(monkeypatch, name, route, body):
    srv = FakeServer({route: lambda _: (200, body)})
    monkeypatch.setitem(run.ENGINES, name, {**run.ENGINES[name], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        assert run.served(name) == run.ENGINES[name]["served"][2]
    finally:
        srv.close()


def test_a_server_running_another_model_is_refused(monkeypatch):
    # kev-0.8b, kev-4b and kev-9b share one port; the engine name alone does not say which adapter is up
    srv = FakeServer({"/v1/models": lambda _: (200, {"models": [{"run": "jaredpalmer/kev-4b"}]})})
    monkeypatch.setitem(run.ENGINES, "kev-9b", {**run.ENGINES["kev-9b"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match="jaredpalmer/kev-4b.*jaredpalmer/kev-9b"):
            run.served("kev-9b")
    finally:
        srv.close()


def test_main_measures_nothing_when_a_server_is_the_wrong_model(monkeypatch, tmp_path):
    srv = FakeServer({"/v1/models": lambda _: (200, {"models": [{"run": "jaredpalmer/kev-4b"}]})})
    monkeypatch.setitem(run.ENGINES, "kev-9b", {**run.ENGINES["kev-9b"], "url": f"http://127.0.0.1:{srv.port}"})
    monkeypatch.setattr(run, "load_questions", lambda path, count: ITEMS)
    try:
        with pytest.raises(SystemExit, match="kev-9b"):
            run_main(monkeypatch, tmp_path, "--engine", "kev-9b")
    finally:
        srv.close()
    assert not (tmp_path / "runs").exists() or not list((tmp_path / "runs").rglob("*.jsonl"))


def test_an_interrupted_run_keeps_the_previous_log(monkeypatch, tmp_path):
    qs = tmp_path / "set.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in ITEMS))
    old = tmp_path / "runs" / "set" / "clm.jsonl"
    old.parent.mkdir(parents=True)
    old.write_text("previous run\n")

    def interrupted(engine, items, raw, reps, timeout):
        raise KeyboardInterrupt

    monkeypatch.setattr(run, "served", lambda engine: "x")
    monkeypatch.setattr(run, "bench", interrupted)
    with pytest.raises(KeyboardInterrupt):
        run_main(monkeypatch, tmp_path, "--engine", "clm", "--questions", str(qs))
    assert old.read_text() == "previous run\n"


def test_header_records_what_the_server_said_it_serves(engine, monkeypatch, tmp_path):
    srv = FakeServer({"/v1/systemone": lambda b: (200, {"answers": {"u": {"type": "noul", "noul": 0.9}}}),
                      "/health": lambda _: (200, {"model": "fake-1"})})
    name = engine(srv.port)
    monkeypatch.setitem(run.ENGINES[name], "served", ("/health", ("model",), "fake-1"))
    qs = tmp_path / "set.jsonl"
    qs.write_text("".join(json.dumps(it) + "\n" for it in ITEMS))
    try:
        run_main(monkeypatch, tmp_path, "--engine", name, "--questions", str(qs), "--reps", "1")
    finally:
        srv.close()
    header = json.loads((tmp_path / "runs" / "set" / f"{name}.jsonl").read_text().splitlines()[0])["header"]
    assert header["served"] == "fake-1"


def test_smoke_checks_what_the_server_runs(monkeypatch):
    srv = FakeServer({"/v1/models": lambda _: (200, {"models": [{"run": "jaredpalmer/kev-4b"}]}),
                      "/v1/systemone": lambda b: (200, {"answers": {}})})
    monkeypatch.setitem(run.ENGINES, "kev-9b", {**run.ENGINES["kev-9b"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match="kev-4b"):
            run.smoke("kev-9b")
    finally:
        srv.close()


def smoke_answers(urgency=0.41, choice="billing", billing=0.9, frustration=1.98):
    return {"urgency": {"type": "noul", "noul": urgency},
            "department": {"type": "choice", "choice": choice,
                           "probabilities": {"billing": billing, "technical": 1 - billing}},
            "frustration": {"type": "score", "score": frustration}}


def test_smoke_grades_reference_answers_clean(monkeypatch):
    srv = FakeServer({"/v1/systemone": lambda b: (200, {"answers": smoke_answers()})})
    monkeypatch.setitem(run.ENGINES, "clm", {**run.ENGINES["clm"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        assert run.smoke("clm") == []
    finally:
        srv.close()


def test_smoke_reports_answers_off_the_reference(monkeypatch):
    srv = FakeServer({"/v1/systemone": lambda b: (200, {"answers": smoke_answers(
        urgency=0.9, choice="technical", billing=0.1, frustration=0.5)})})
    monkeypatch.setitem(run.ENGINES, "clm", {**run.ENGINES["clm"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        fails = run.smoke("clm")
    finally:
        srv.close()
    assert len(fails) == 3
    assert any("department" in f for f in fails)
    assert any("urgency" in f for f in fails)
    assert any("frustration" in f for f in fails)


def test_unreadable_identity_is_an_error(monkeypatch):
    srv = FakeServer({"/v1/models": lambda _: (200, {"models": []})})
    monkeypatch.setitem(run.ENGINES, "kev-4b", {**run.ENGINES["kev-4b"], "url": f"http://127.0.0.1:{srv.port}"})
    try:
        with pytest.raises(run.EngineError, match="cannot read what"):
            run.served("kev-4b")
    finally:
        srv.close()


def test_hub_revision_is_the_pinned_kev_revision():
    assert run.hub_revision("kev-4b") == run.KEV_REVISIONS["4b"]
    assert run.hub_revision("winnow") is None
    assert run.hub_revision("von") is None


@pytest.mark.parametrize("engine", ["kev-0.8b", "kev-4b", "kev-9b"])
def test_serve_kev_run_is_what_the_bench_expects(engine):
    # The run pins the adapter's Hub revision; bench/run.py checks /v1/models against the same string.
    r = sh("scripts/serve-kev.sh", "--print-run", engine)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == run.ENGINES[engine]["served"][2]


def test_serve_kev_refuses_another_commit(tmp_path):
    kev = tmp_path / "kev"
    (kev / "kev").mkdir(parents=True)
    (kev / "kev" / "serve.py").write_text("")
    git = lambda *a: subprocess.run(["git", "-C", str(kev), *a], check=True, capture_output=True)  # noqa: E731
    git("init", "-q")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "other")
    r = sh("scripts/serve-kev.sh", env={**fake_on_path(tmp_path, "uv"), "KEV_PORT": str(free_port()),
                                        "KEV_DIR": str(kev)})
    assert r.returncode == 1 and "0fe8fc9" in r.stderr


@pytest.mark.parametrize("script, args, engine", [("scripts/serve-startlux.sh", [], "startlux-4b"),
                                                  ("scripts/serve-onejev.sh", [], "onejev-4b"),
                                                  ("scripts/serve-jevstyle.sh", ["0.8b"], "jev-style-0.8b"),
                                                  ("scripts/serve-jevstyle.sh", ["2b"], "jev-style-2b"),
                                                  ("scripts/serve-jev.sh", [], "jev-9b"),
                                                  ("scripts/serve-startlux.sh", ["0.8b"], "startlux-0.8b"),
                                                  ("scripts/serve-gutsy.sh", [], "gutsy-0.8b"),
                                                  ("scripts/serve-intern.sh", ["0.8b"], "intern-0.8b"),
                                                  ("scripts/serve-intern.sh", ["2b"], "intern-2b"),
                                                  ("scripts/serve-intern.sh", ["4b"], "intern-4b"),
                                                  ("scripts/serve-sysone.sh", [], "sysone-0.4b"),
                                                  ("scripts/serve-pplx.sh", [], "pplx-decider-1.3")])
def test_serve_name_is_what_the_bench_expects(script, args, engine):
    # The name pins the model files and revision; bench/run.py checks /health against the same string.
    r = sh(script, *args, "--print-name")
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == run.ENGINES[engine]["model"] == run.ENGINES[engine]["served"][2]


def test_readme_charts_match_the_reports():
    # README's charts are drawn from the committed reports; a new run must redraw them (bench/charts.py).
    for path, content in charts.charts().items():
        assert path.read_text() == content, f"{path.name} is stale: uv run python bench/charts.py"

def test_a_set_behind_a_symlink_is_still_labelled_repo_relative(tmp_path, monkeypatch):
    # A worktree links bench/data to the original checkout's; following the link would leave the repo and give an
    # absolute label, which score.py refuses to mix with the relative one in the same directory.
    (tmp_path / "x.jsonl").write_text("")
    link = ROOT / "bench" / f".test-link-{os.getpid()}"
    link.symlink_to(tmp_path)
    try:
        monkeypatch.chdir(ROOT)
        assert run.questions_label(Path("bench") / link.name / "x.jsonl") == f"bench/{link.name}/x.jsonl"
    finally:
        link.unlink()
    assert run.questions_label(tmp_path / "x.jsonl") == str((tmp_path / "x.jsonl").resolve())
