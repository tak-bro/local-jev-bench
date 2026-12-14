"""Serve a decision model that ships only a Python `predict(request) -> response` over TypeSafe's `POST /v1/systemone`
wire format, so bench/run.py can measure it.

    uv run --no-project --python 3.12 --with-requirements <model>/requirements.txt \
        serve/predict_server.py --backend intern --model <snapshot> --name Intern-Decision-4B@38c9daf --port 8140

The model's own code builds the prompt, runs the forward pass and calibrates: this adapter only loads it on `--device`
(Metal by default), answers one request at a time, and maps its refusals to HTTP. Each backend is the loading code
its model card prints; the environment (the model's own requirements) comes from the serve script.
- intern: Intern-Decision (internlm), whose snapshot carries `inference.py` with `DecisionEngine(...).predict()`.
- sysone: a model saved by the `sysone` package (`SystemOneModel.load(...).predict(state, questions)`).
- pplx: Perplexity's pplx-decider v1.3, whose snapshot carries `source/src/pplx_decider` (`Decider(...).decide()`,
  one request per call, the card's reference path).
- openthai: iApp's OpenThai-SystemOne through its `openthai-systemone` package's client (what its own server calls;
  that server reports no model on /healthz and loads lazily).
"""

from __future__ import annotations

import argparse
import json
import socketserver
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

Predict = Callable[[dict], dict]


def load_intern(model: Path, device: str) -> Predict:
    sys.path.insert(0, str(model))
    from inference import DecisionEngine  # the snapshot's own module, with its fitted temperature

    engine = DecisionEngine(checkpoint=str(model), device=device)
    return engine.predict


def load_sysone(model: Path, device: str) -> Predict:
    from sysone import SystemOneModel

    m = SystemOneModel.load(str(model), device=device)
    return lambda request: m.predict(request["state"], request["questions"])


def load_pplx(model: Path, device: str) -> Predict:
    sys.path.insert(0, str(model / "source" / "src"))
    from pplx_decider import Decider  # the snapshot's own source tree

    decider = Decider.from_pretrained(model, device=device)
    return decider.decide


def load_openthai(model: Path, device: str) -> Predict:
    from openthai_systemone.client import SystemOneClient  # its dtype default off CUDA: float32

    client = SystemOneClient(str(model), device=device)
    return lambda request: client.system_one(request["state"], request["questions"]).model_dump(exclude_none=True)


BACKENDS: dict[str, Callable[[Path, str], Predict]] = {"intern": load_intern, "sysone": load_sysone,
                                                       "pplx": load_pplx, "openthai": load_openthai}


def answer(predict: Predict, lock: threading.Lock, name: str, body: dict) -> tuple[int, dict]:
    """(HTTP status, payload): the model's answers under `name`, its request errors as 422, anything else as 500."""
    request = {k: body[k] for k in ("state", "questions") if k in body}
    try:
        with lock:  # one forward pass at a time on the device
            out = predict(request)
    except (ValueError, KeyError, TypeError) as e:  # the model's own request validation
        return 422, {"detail": {"code": "INVALID_REQUEST", "message": str(e)}}
    except Exception as e:  # answer it, so the bench does not see a dropped connection
        return 500, {"detail": f"adapter failed: {e!r}"}
    if not isinstance(out, dict) or not isinstance(out.get("answers"), dict):
        return 500, {"detail": f"model returned no answers: {str(out)[:200]}"}
    return 200, {"model": name, "answers": out["answers"]}


class LocalHTTPServer(ThreadingHTTPServer):
    """Sets server_name from the address instead of resolving it (see serve/anyjev_server.py LocalHTTPServer)."""

    def server_bind(self) -> None:
        socketserver.TCPServer.server_bind(self)
        host, port = self.server_address[:2]
        self.server_name = host
        self.server_port = port


def make_server(predict: Predict, name: str, port: int, host: str = "127.0.0.1") -> ThreadingHTTPServer:
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/health":
                return self._send(404, {"detail": f"no route {self.path}"})
            self._send(200, {"status": "ok", "model": name})

        def do_POST(self):
            if self.path != "/v1/systemone":
                return self._send(404, {"detail": f"no route {self.path}"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            except ValueError as e:
                return self._send(400, {"detail": f"body is not JSON: {e}"})
            if not isinstance(body, dict):
                return self._send(400, {"detail": "body must be a JSON object"})
            self._send(*answer(predict, lock, name, body))

        def _send(self, status: int, payload: dict):
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    return LocalHTTPServer((host, port), Handler)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=sorted(BACKENDS), required=True)
    ap.add_argument("--model", type=Path, required=True, help="local snapshot of the model repo")
    ap.add_argument("--name", required=True, help="what /health reports, e.g. <model>@<revision>")
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()
    predict: Any = BACKENDS[args.backend](args.model, args.device)
    server = make_server(predict, args.name, args.port)
    print(f"{args.backend} adapter on 127.0.0.1:{args.port} ({args.name}, {args.device})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
