"""The pi-rpc bridge (ADR 0044): one persistent `pi --mode rpc` subprocess
per doc, started lazily on that doc's first comment and kept alive across
every later comment on that same doc over the same stdin -- stateful, so a
comment like "/clear" resets that doc's own pi context the same way it
would in a real CLI session, instead of starting a fresh process per
comment.

Wire protocol -- a documented choice, not a verified fact: pi's real
`--mode rpc` JSON schema isn't available to check against in this
environment, so this bridge picks the simplest reasonable shape, one JSON
object per line each direction: request `{"text": <comment text>}`,
response read as one line of JSON off stdout, whose own `"text"` field
(falling back to re-serializing the whole decoded object if `"text"` is
absent) becomes the reply posted back to the doc. Swap this encode/decode
if the real protocol turns out to differ -- it's isolated to `send()`
below, nothing else in this module or `daemon.py` assumes a particular wire
shape.

A dead/crashed subprocess (exited, or a blank/non-JSON stdout line) marks
that doc's session paused and raises `BridgeCrashed` -- this bridge never
restarts a session on its own; only an explicit `restart()` call does.
"""
from __future__ import annotations

import json
import subprocess
import threading
from dataclasses import dataclass

from bridges.base import Bridge, BridgeCrashed


@dataclass
class _Session:
    process: subprocess.Popen[str]
    paused: bool = False


class PiRpcBridge(Bridge):
    def __init__(
        self,
        pi_command: str = "pi",
        extra_args: tuple[str, ...] = ("--mode", "rpc"),
    ):
        self._argv = [pi_command, *extra_args]
        self._sessions: dict[str, _Session] = {}
        self._lock = threading.Lock()

    def _start_session(self, doc: str) -> _Session:
        process = subprocess.Popen(
            self._argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,  # line-buffered -- both sides exchange one line at a time
        )
        session = _Session(process=process)
        self._sessions[doc] = session
        return session

    def send(self, doc: str, text: str) -> str:
        with self._lock:
            session = self._sessions.get(doc)
            if session is None:
                session = self._start_session(doc)
            if session.paused:
                raise BridgeCrashed(
                    f"pi-rpc session for doc {doc!r} is paused -- call restart() first"
                )

            stdin = session.process.stdin
            stdout = session.process.stdout
            assert stdin is not None and stdout is not None
            try:
                stdin.write(json.dumps({"text": text}) + "\n")
                stdin.flush()
                line = stdout.readline()
            except (BrokenPipeError, OSError):
                line = ""

            if session.process.poll() is not None or not line:
                session.paused = True
                raise BridgeCrashed(
                    f"pi process for doc {doc!r} exited (code {session.process.poll()})"
                )

            try:
                response = json.loads(line)
            except json.JSONDecodeError:
                session.paused = True
                raise BridgeCrashed(
                    f"pi process for doc {doc!r} sent a non-JSON response: {line!r}"
                )

        if isinstance(response, dict) and "text" in response:
            return str(response["text"])
        return json.dumps(response)

    def restart(self, doc: str) -> None:
        with self._lock:
            old = self._sessions.pop(doc, None)
            if old is not None and old.process.poll() is None:
                old.process.terminate()
            # A fresh session is started lazily on the next send() call.

    def is_paused(self, doc: str) -> bool:
        with self._lock:
            session = self._sessions.get(doc)
            return session is not None and session.paused
