"""The pi-rpc bridge (ADR 0044): one persistent `pi --mode rpc` subprocess
per doc, started lazily on that doc's first comment and kept alive across
every later comment on that same doc over the same stdin -- stateful, so a
comment like "/clear" resets that doc's own pi context the same way it
would in a real CLI session, instead of starting a fresh process per
comment.

Wire protocol -- Pi's real `--mode rpc` JSONL protocol, verified against the
`@earendil-works/pi-coding-agent` package's own `docs/rpc.md`,
`docs/rpc-commands.md`, and `docs/json.md`, plus a by-hand run of the
installed `pi` binary: one JSON record per line each direction.

Outgoing: a `prompt` command, `{"id": <generated>, "type": "prompt",
"message": <comment text>}`. The `prompt` command's own schema (verified
against the installed package's `dist/modes/rpc/rpc-types.d.ts` and
`rpc-mode.js`) has no field besides `message` that reaches the model at
all -- any extra top-level key is silently dropped by Pi's own RPC handler
-- so `section_id` cannot travel as a sibling field next to `message`. It
is instead prefixed into `message` itself, on every send (not only on a
section change): `<section_id>{section_id}</section_id>` followed by a
newline and the comment's original text, verbatim. This is the only way
Pi can learn which section a comment belongs to at all.

Incoming, in order:
1. One `response` record for that same `id`. `success: false` means the
   prompt was rejected before any run started (for example, no model
   configured) -- this is a normal, reportable outcome, not a crash; its
   `error` string becomes the reply text. `success: true` means the prompt
   was accepted ("started"), queued, or already fully "handled" (e.g. an
   extension command) -- see `data.disposition`.
2. If a run started (not "handled"), a stream of session-event records
   follows with no `id`: `message_update` events whose
   `assistantMessageEvent.type == "text_delta"` are accumulated (by
   `.delta`) into the reply's final-answer text, and ones whose type is
   `"thinking_delta"` (verified against the installed
   `@earendil-works/pi-ai` package's own `dist/types.d.ts`
   `AssistantMessageEvent` union -- a real, distinct event type alongside
   `text_delta`, not a guess) are accumulated separately into the reply's
   thinking text (adr/0047) -- both kept until an `agent_settled` event
   arrives, which is the signal that Pi has no more automatic work queued
   for this run (`agent_end` fires earlier but can still be followed by
   retries/compaction/follow-up work, so it is not the completion signal).
   The two accumulated strings become the reply's `thinking` and `text`
   (see `bridges.base.BridgeReply`).

A dead/crashed subprocess (exited, a closed stdout before a record was
read, or an unparseable stdout line) marks that doc's session paused and
raises `BridgeCrashed` -- this bridge never restarts a session on its own;
only an explicit `restart()` call does. A clean `success: false` response
from Pi itself (e.g. "no model configured") is distinct from this: it is
surfaced as an ordinary reply, not a crash.

`skill_prompt_path`, when given, has its content read once at construction
time and appended to every spawned subprocess's argv as
`--append-system-prompt <text>` -- the mechanism `scripts/bridges/
pi_skill_prompt.md` rides on to tell Pi about the hub's HTTP API (see
`agents/coop-api.md`, served dynamically at `GET /api/agents.md`) without
this project maintaining an MCP server. Unlike `pi_command`, a bad path here
is checked eagerly at construction time, not lazily on first `send()`: it's
a bridge-level misconfiguration that would be identical for every doc, not a
per-doc runtime failure.

The file's content is passed as literal text, not the path itself, because
it contains the `{HUB_URL}` placeholder (see `pi_skill_prompt.md`): `hub_url`
is substituted in before the text ever reaches Pi's argv, so the hub address
Pi is told to fetch `/api/agents.md` from is always this bridge's own
configured `hub_url` (ADR 0044's `BridgeConfig.hub_url`/
`PI_BRIDGE_HUB_URL`), not a hardcoded `localhost` that would be wrong if the
bridge and the `pi` subprocess ever ran in different network
namespaces/containers.
"""
from __future__ import annotations

import json
import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bridges.base import Bridge, BridgeCrashed, BridgeReply

# The literal token pi_skill_prompt.md uses to mark where the bridge's own
# configured hub_url belongs -- substituted below before the text is ever
# handed to Pi's --append-system-prompt argv. Kept greppable/exported so a
# future prompt file (or a test) can reference the same constant instead of
# re-typing the braces.
HUB_URL_PLACEHOLDER = "{HUB_URL}"


@dataclass
class _Session:
    process: subprocess.Popen[str]
    paused: bool = False
    _next_id: int = 1

    def next_id(self) -> str:
        request_id = f"req-{self._next_id}"
        self._next_id += 1
        return request_id


class PiRpcBridge(Bridge):
    def __init__(
        self,
        pi_command: str = "pi",
        extra_args: tuple[str, ...] = ("--mode", "rpc", "--no-session"),
        skill_prompt_path: Path | None = None,
        hub_url: str = "http://127.0.0.1:7010",
    ):
        self._argv = [pi_command, *extra_args]
        if skill_prompt_path is not None:
            # A bad/missing path here is a bridge-level misconfiguration, not
            # a per-doc session failure -- it would affect every doc's
            # subprocess identically, so it's checked once, eagerly, here,
            # rather than surfacing per-doc as a BridgeCrashed on the first
            # send() (the same way a bad pi_command only surfaces lazily,
            # since that one genuinely can't be checked until Popen tries).
            if not skill_prompt_path.is_file():
                raise ValueError(
                    f"pi skill prompt file not found: {skill_prompt_path!r}"
                )
            # Passed as substituted text, not the path itself: pi's
            # --append-system-prompt accepts either, and the file's
            # HUB_URL_PLACEHOLDER must become this bridge's actual hub_url
            # before Pi ever reads it (see module docstring).
            skill_prompt_text = skill_prompt_path.read_text(encoding="utf-8")
            skill_prompt_text = skill_prompt_text.replace(HUB_URL_PLACEHOLDER, hub_url)
            self._argv += ["--append-system-prompt", skill_prompt_text]
        self._sessions: dict[str, _Session] = {}
        self._lock = threading.Lock()

    def _start_session(self, doc: str) -> _Session:
        try:
            process = subprocess.Popen(
                self._argv,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=1,  # line-buffered -- both sides exchange one line at a time
            )
        except OSError as e:
            # Covers a missing/unresolvable command (FileNotFoundError), a
            # command that isn't executable (PermissionError), and any other
            # OSError the OS can raise trying to spawn the process at all --
            # none of these ever get as far as producing a _Session, so they
            # go through the exact same BridgeCrashed contract as a session
            # dying mid-conversation rather than killing the whole daemon.
            raise BridgeCrashed(
                f"pi process for doc {doc!r} failed to start "
                f"(command {self._argv!r}): {e}"
            )
        session = _Session(process=process)
        self._sessions[doc] = session
        return session

    def send(self, doc: str, text: str, section_id: str) -> BridgeReply:
        with self._lock:
            session = self._sessions.get(doc)
            if session is None:
                session = self._start_session(doc)
            if session.paused:
                raise BridgeCrashed(
                    f"pi-rpc session for doc {doc!r} is paused -- call restart() first"
                )

            # Prefixed every time (not only on a section change, see module
            # docstring) -- this is the only channel that reaches the model
            # at all, since no sibling field in the `prompt` command does.
            message = f"<section_id>{section_id}</section_id>\n{text}"
            try:
                return self._send_locked(doc, session, message)
            except BridgeCrashed:
                session.paused = True
                raise

    def _send_locked(self, doc: str, session: _Session, text: str) -> BridgeReply:
        stdin = session.process.stdin
        stdout = session.process.stdout
        assert stdin is not None and stdout is not None

        request_id = session.next_id()
        command = {"id": request_id, "type": "prompt", "message": text}
        try:
            stdin.write(json.dumps(command) + "\n")
            stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise BridgeCrashed(f"pi process for doc {doc!r}: failed writing to stdin: {e}")

        response = self._read_record(doc, session, stdout)
        if response.get("type") != "response" or response.get("id") != request_id:
            raise BridgeCrashed(
                f"pi process for doc {doc!r} sent an unexpected record instead of a "
                f"'prompt' response: {response!r}"
            )

        if not response.get("success", False):
            error = response.get("error", "unknown error")
            return BridgeReply(thinking="", text=f"pi error: {error}")

        disposition = (response.get("data") or {}).get("disposition")
        if disposition == "handled":
            # No run started for this prompt (e.g. an extension command
            # consumed it directly) -- nothing further to wait for.
            return BridgeReply(thinking="", text="")

        return self._collect_reply(doc, session, stdout)

    def _collect_reply(self, doc: str, session: _Session, stdout: Any) -> BridgeReply:
        # Two separate flat-list accumulators, one per assistantMessageEvent
        # type, each just concatenated in arrival order regardless of
        # contentIndex -- the same simplifying assumption the pre-existing
        # text_delta accumulation already made (contentIndex is not used to
        # bucket/interleave multiple concurrent blocks of the same type).
        # Thinking and text chunks never share a list, so the two kinds of
        # content can never bleed into each other even though each one's own
        # same-type chunks are flattened together.
        thinking_chunks: list[str] = []
        text_chunks: list[str] = []
        while True:
            event = self._read_record(doc, session, stdout)
            event_type = event.get("type")
            if event_type == "message_update":
                assistant_event = event.get("assistantMessageEvent") or {}
                assistant_event_type = assistant_event.get("type")
                if assistant_event_type == "text_delta":
                    text_chunks.append(str(assistant_event.get("delta", "")))
                elif assistant_event_type == "thinking_delta":
                    thinking_chunks.append(str(assistant_event.get("delta", "")))
            elif event_type == "agent_settled":
                return BridgeReply(thinking="".join(thinking_chunks), text="".join(text_chunks))
            # Every other event type (agent_end, turn_start, turn_end,
            # tool-execution events, bash_execution_update, ...) is activity
            # this bridge has no opinion on; keep reading until agent_settled.

    def _read_record(self, doc: str, session: _Session, stdout: Any) -> dict[str, Any]:
        try:
            line = stdout.readline()
        except (BrokenPipeError, OSError) as e:
            raise BridgeCrashed(f"pi process for doc {doc!r}: failed reading stdout: {e}")

        if session.process.poll() is not None or not line:
            raise BridgeCrashed(
                f"pi process for doc {doc!r} exited (code {session.process.poll()})"
            )

        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            raise BridgeCrashed(
                f"pi process for doc {doc!r} sent a non-JSON line: {line!r}"
            )

        if not isinstance(record, dict):
            raise BridgeCrashed(
                f"pi process for doc {doc!r} sent a non-object JSON record: {line!r}"
            )

        return record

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
