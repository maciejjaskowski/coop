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
section change): `<doc>{doc}</doc>`, `<section_id>{section_id}</section_id>`
and `<comment_id>{comment_id}</comment_id>` (the id Pi sends back in
`POST /api/reply` so its own reply is linked to the comment) each on its
own line, followed by the comment's original text, verbatim.
This is the only way Pi can learn which doc and section a comment belongs
to at all.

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
   `.delta`) into the reply's final-answer text (a text delta that does
   not directly follow another text delta -- Pi emits `text_start`,
   `text_delta` and `text_end` as separate `message_update` records per
   block -- starts a new block and is joined to the earlier text with
   `REPLY_BLOCK_SEPARATOR`, unless a newline already sits at the join;
   deltas of one block are joined as is), and ones whose type is
   `"thinking_delta"` (verified against the installed
   `@earendil-works/pi-ai` package's own `dist/types.d.ts`
   `AssistantMessageEvent` union -- a real, distinct event type alongside
   `text_delta`, not a guess) are accumulated separately into the reply's
   thinking text (adr/0047) -- both kept until an `agent_settled` event
   arrives, which is the signal that Pi has no more automatic work queued
   for this run (`agent_end` fires earlier but can still be followed by
   retries/compaction/follow-up work, so it is not the completion signal).
   The two accumulated strings become the reply's `thinking` and `text`
   (see `bridges.base.BridgeReply`). Pi posts its own reply during the turn,
   before `agent_settled`, so the thinking cannot wait for the end of the
   turn (adr/0047 wants it first): when a `message_update` of type
   `toolcall_end` completes a reply call (same test as below, on the event's
   `toolCall.name` and `toolCall.arguments`), which Pi sees before it
   executes that call, the thinking accumulated so far goes to the
   `post_thinking` callback of `send()`. Later thinking of that turn is
   dropped, so a turn never posts more than one thinking reply. A `tool_execution_start` for the
   `bash` tool whose command has a `curl` segment that mentions `/api/reply`
   and carries curl's own `-f`/`--fail` flag (so an HTTP error status makes
   the call exit non-zero; a call without it is never counted, because its
   tool result would look successful even after a 4xx or 5xx) is counted
   only when nothing hides curl's exit code: `||`, `;`, `&`, a newline, or
   a pipe without `pipefail` disqualify the command, and a `-f` that
   belongs to another command or sits inside a quoted argument does not
   count. A leading `set -o pipefail &&` makes a pipe acceptable.
   The `tool_execution_start` must be followed by a
   `tool_execution_end` with the same `toolCallId` and no `isError`, means
   Pi posted its answer to the hub itself (the skill prompt tells it to);
   the reply is then flagged `posted_own_reply` so the daemon does not post
   Pi's closing narration as a second answer.

Monitoring: every `send()` logs one INFO line on logger `pi_bridge`, also
when the send fails: `doc <doc>: send timing total=<s> lock_wait=<s>
first_record=<s> response=<s> agent_settled=<s> spawned_process=<bool>`.
`lock_wait` is the time the send waited for the bridge-wide lock held by
other sends (sends stay serialized, ADR 0044); the other timings start once
the lock is held. Stages not reached show `n/a`. Read them with
`grep "send timing" <bridge log>` (the log named by start-pi-bridge.sh).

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
import logging
import re
import shlex
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bridges.base import Bridge, BridgeCrashed, BridgeReply, ThinkingPoster
from bridges.config import LOGGER_NAME

# The literal token pi_skill_prompt.md uses to mark where the bridge's own
# configured hub_url belongs -- substituted below before the text is ever
# handed to Pi's --append-system-prompt argv. Kept greppable/exported so a
# future prompt file (or a test) can reference the same constant instead of
# re-typing the braces.
HUB_URL_PLACEHOLDER = "{HUB_URL}"

REPLY_BLOCK_SEPARATOR = "\n\n"

REPLY_ENDPOINT_PATH = "/api/reply"
SHELL_TOOL_NAME = "bash"
TOOL_CALL_END_EVENT_TYPE = "toolcall_end"
TOOL_CALL_FIELD = "toolCall"
TOOL_CALL_NAME_FIELD = "name"
TOOL_CALL_ARGUMENTS_FIELD = "arguments"
CURL_COMMAND_NAME = "curl"
CURL_FAIL_FLAG_PATTERN = re.compile(r"--fail(?:-with-body)?|-[A-Za-z]*f[A-Za-z]*")
PIPE_OPERATORS = frozenset({"|", "|&"})
PIPEFAIL_PREFIX = ["set", "-o", "pipefail", "&&"]
AND_OPERATOR = "&&"
LINE_CONTINUATION = "\\\n"
CURL_VALUE_OPTIONS = frozenset(
    {
        "-d", "-H", "-X", "-u", "-o", "-A", "-e", "-b", "-F", "-w", "-m", "-T", "-x", "-K",
        "--data", "--data-raw", "--data-binary", "--data-urlencode", "--header", "--request",
        "--user", "--output", "--url", "--max-time", "--json",
    }
)
EXIT_CODE_HIDING_OPERATORS = frozenset({"||", ";", "&", "\n"})
SHELL_WHITESPACE = " \t\r"
SHELL_PUNCTUATION = "();<>|&\n"

logger = logging.getLogger(LOGGER_NAME)

NOT_REACHED = "n/a"
LOGGED_SECONDS_DECIMALS = 3

PROMPT_MESSAGE_TEMPLATE = (
    "<doc>{doc}</doc>\n<section_id>{section_id}</section_id>\n"
    "<comment_id>{comment_id}</comment_id>\n{text}"
)


def _newline_at_join(earlier: str, later: str) -> bool:
    return earlier.endswith("\n") or later.startswith("\n")


def _shell_tokens(command: str) -> list[str] | None:
    lexer = shlex.shlex(command.replace(LINE_CONTINUATION, " ").strip(), posix=True, punctuation_chars=SHELL_PUNCTUATION)
    lexer.whitespace = SHELL_WHITESPACE
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        return None
    return [_without_trailing_newline(token) for token in tokens]


def _without_trailing_newline(token: str) -> str:
    return token.rstrip("\n") or token


def _is_failing_reply_curl(segment: list[str]) -> bool:
    if not segment or segment[0] != CURL_COMMAND_NAME:
        return False
    posts_reply = any(REPLY_ENDPOINT_PATH in token for token in segment)
    has_fail_flag = any(
        CURL_FAIL_FLAG_PATTERN.fullmatch(token) and earlier not in CURL_VALUE_OPTIONS
        for earlier, token in zip(segment, segment[1:])
    )
    return posts_reply and has_fail_flag


def _split_segments(tokens: list[str]) -> list[list[str]]:
    segments: list[list[str]] = [[]]
    for token in tokens:
        if token in PIPE_OPERATORS or token == AND_OPERATOR:
            segments.append([])
        else:
            segments[-1].append(token)
    return segments


def _is_reply_call(tool_name: Any, arguments: Any) -> bool:
    if tool_name != SHELL_TOOL_NAME:
        return False
    command = str((arguments or {}).get("command", ""))
    tokens = _shell_tokens(command)
    if tokens is None or EXIT_CODE_HIDING_OPERATORS.intersection(tokens):
        return False
    pipes_keep_exit_code = tokens[: len(PIPEFAIL_PREFIX)] == PIPEFAIL_PREFIX
    if PIPE_OPERATORS.intersection(tokens) and not pipes_keep_exit_code:
        return False
    segments = _split_segments(tokens)
    return any(_is_failing_reply_curl(segment) for segment in segments)


def _completes_reply_call(assistant_event: dict[str, Any]) -> bool:
    if assistant_event.get("type") != TOOL_CALL_END_EVENT_TYPE:
        return False
    tool_call = assistant_event.get(TOOL_CALL_FIELD) or {}
    return _is_reply_call(
        tool_call.get(TOOL_CALL_NAME_FIELD), tool_call.get(TOOL_CALL_ARGUMENTS_FIELD)
    )


def _hand_over_thinking(post_thinking: ThinkingPoster, thinking_chunks: list[str]) -> None:
    if not thinking_chunks:
        return
    try:
        post_thinking("".join(thinking_chunks))
    except Exception as e:
        logger.error("posting the thinking reply before pi's own reply failed: %s", e)
    thinking_chunks.clear()


class _SendTimings:
    def __init__(self, spawned_process: bool, lock_wait_seconds: float):
        self.spawned_process = spawned_process
        self._lock_wait_seconds = lock_wait_seconds
        self._started_at = time.monotonic()
        self._first_record_seconds: float | None = None
        self._response_seconds: float | None = None
        self._settled_seconds: float | None = None

    def _elapsed(self) -> float:
        return time.monotonic() - self._started_at

    def mark_record_read(self) -> None:
        if self._first_record_seconds is None:
            self._first_record_seconds = self._elapsed()

    def mark_response(self) -> None:
        self._response_seconds = self._elapsed()

    def mark_settled(self) -> None:
        self._settled_seconds = self._elapsed()

    def describe(self) -> str:
        return (
            f"total={_format_seconds(self._elapsed())} "
            f"lock_wait={_format_seconds(self._lock_wait_seconds)} "
            f"first_record={_format_seconds(self._first_record_seconds)} "
            f"response={_format_seconds(self._response_seconds)} "
            f"agent_settled={_format_seconds(self._settled_seconds)} "
            f"spawned_process={self.spawned_process}"
        )


def _format_seconds(seconds: float | None) -> str:
    return NOT_REACHED if seconds is None else f"{seconds:.{LOGGED_SECONDS_DECIMALS}f}s"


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

    def send(
        self,
        doc: str,
        text: str,
        section_id: str,
        comment_id: str,
        post_thinking: ThinkingPoster | None = None,
    ) -> BridgeReply:
        entered_at = time.monotonic()
        with self._lock:
            lock_wait_seconds = time.monotonic() - entered_at
            session = self._sessions.get(doc)
            timings = _SendTimings(
                spawned_process=session is None, lock_wait_seconds=lock_wait_seconds
            )
            try:
                if session is None:
                    session = self._start_session(doc)
                if session.paused:
                    raise BridgeCrashed(
                        f"pi-rpc session for doc {doc!r} is paused -- call restart() first"
                    )
                return self._send_locked(
                    doc, session, timings, text, section_id, comment_id, post_thinking
                )
            except BridgeCrashed:
                if session is not None:
                    session.paused = True
                raise
            finally:
                logger.info("doc %s: send timing %s", doc, timings.describe())

    def _send_locked(
        self,
        doc: str,
        session: _Session,
        timings: _SendTimings,
        text: str,
        section_id: str,
        comment_id: str,
        post_thinking: ThinkingPoster | None,
    ) -> BridgeReply:
        stdin = session.process.stdin
        stdout = session.process.stdout
        assert stdin is not None and stdout is not None

        message = PROMPT_MESSAGE_TEMPLATE.format(
            doc=doc, section_id=section_id, comment_id=comment_id, text=text
        )
        request_id = session.next_id()
        command = {"id": request_id, "type": "prompt", "message": message}
        try:
            stdin.write(json.dumps(command) + "\n")
            stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise BridgeCrashed(f"pi process for doc {doc!r}: failed writing to stdin: {e}")

        response = self._read_record(doc, session, stdout, timings)
        if response.get("type") != "response" or response.get("id") != request_id:
            raise BridgeCrashed(
                f"pi process for doc {doc!r} sent an unexpected record instead of a "
                f"'prompt' response: {response!r}"
            )

        timings.mark_response()

        if not response.get("success", False):
            error = response.get("error", "unknown error")
            return BridgeReply(thinking="", text=f"pi error: {error}")

        disposition = (response.get("data") or {}).get("disposition")
        if disposition == "handled":
            # No run started for this prompt (e.g. an extension command
            # consumed it directly) -- nothing further to wait for.
            return BridgeReply(thinking="", text="")

        return self._collect_reply(doc, session, stdout, timings, post_thinking)

    def _collect_reply(
        self,
        doc: str,
        session: _Session,
        stdout: Any,
        timings: _SendTimings,
        post_thinking: ThinkingPoster | None,
    ) -> BridgeReply:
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
        previous_event_was_text_delta = False
        reply_call_ids: set[str] = set()
        posted_own_reply = False
        thinking_handed_over = False
        while True:
            event = self._read_record(doc, session, stdout, timings)
            event_type = event.get("type")
            assistant_event = event.get("assistantMessageEvent") or {}
            assistant_event_type = assistant_event.get("type")
            is_text_delta = event_type == "message_update" and assistant_event_type == "text_delta"
            if is_text_delta:
                delta = str(assistant_event.get("delta", ""))
                starts_new_block = bool(text_chunks) and not previous_event_was_text_delta
                if starts_new_block and not _newline_at_join(text_chunks[-1], delta):
                    text_chunks.append(REPLY_BLOCK_SEPARATOR)
                text_chunks.append(delta)
            elif event_type == "message_update" and assistant_event_type == "thinking_delta":
                if not thinking_handed_over:
                    thinking_chunks.append(str(assistant_event.get("delta", "")))
            elif (
                event_type == "message_update"
                and post_thinking is not None
                and not thinking_handed_over
                and _completes_reply_call(assistant_event)
            ):
                thinking_handed_over = True
                _hand_over_thinking(post_thinking, thinking_chunks)
            elif event_type == "tool_execution_start" and _is_reply_call(
                event.get("toolName"), event.get("args")
            ):
                reply_call_ids.add(str(event.get("toolCallId")))
            elif event_type == "tool_execution_end":
                succeeded = not event.get("isError", False)
                if succeeded and str(event.get("toolCallId")) in reply_call_ids:
                    posted_own_reply = True
            elif event_type == "agent_settled":
                timings.mark_settled()
                return BridgeReply(
                    thinking="".join(thinking_chunks),
                    text="".join(text_chunks),
                    posted_own_reply=posted_own_reply,
                )
            previous_event_was_text_delta = is_text_delta
            # Every other event type (agent_end, turn_start, turn_end,
            # tool-execution events, bash_execution_update, ...) is activity
            # this bridge has no opinion on; keep reading until agent_settled.

    def _read_record(
        self, doc: str, session: _Session, stdout: Any, timings: _SendTimings
    ) -> dict[str, Any]:
        try:
            line = stdout.readline()
        except (BrokenPipeError, OSError) as e:
            raise BridgeCrashed(f"pi process for doc {doc!r}: failed reading stdout: {e}")

        if line:
            timings.mark_record_read()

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
