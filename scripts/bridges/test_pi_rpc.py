"""Tests for bridges/pi_rpc.py's persistent-per-doc-subprocess bridge (ADR
0044). Not part of the main pytest suite (see agents/TESTING.md "Standalone
operational scripts" -- same precedent as scripts/test_collect_metrics.py):
run directly with `.venv/bin/python -m pytest scripts/bridges/`.

No real `pi` binary is used or required -- a tiny fake Python script stands
in for it (ADR 0044's "fake, don't require pi installed" constraint),
exercising the real `subprocess.Popen` plumbing end to end: real pipes,
real JSON lines, real process exit codes. Each fake speaks Pi's real
`--mode rpc` wire shape (a `prompt` response followed, when a run starts,
by a `message_update`/`text_delta` stream ending in `agent_settled`) rather
than the flat `{"text": ...}` guess this bridge started with.
"""
import json
import os
import sys
import textwrap
import threading
import time
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from bridges.base import BridgeCrashed  # noqa: E402
from bridges.config import LOGGER_NAME  # noqa: E402
from bridges.pi_rpc import (  # noqa: E402
    HUB_URL_PLACEHOLDER,
    LOGGED_SECONDS_DECIMALS,
    REPLY_BLOCK_SEPARATOR,
    PiRpcBridge,
)

ECHO_PI = textwrap.dedent("""\
    import sys, json
    for line in sys.stdin:
        req = json.loads(line)
        rid = req["id"]
        sys.stdout.write(json.dumps({
            "id": rid, "type": "response", "command": "prompt",
            "success": True, "data": {"disposition": "started"},
        }) + "\\n")
        sys.stdout.flush()
        sys.stdout.write(json.dumps({
            "type": "message_update",
            "assistantMessageEvent": {
                "type": "text_delta", "contentIndex": 0, "delta": "echo:",
            },
        }) + "\\n")
        sys.stdout.write(json.dumps({
            "type": "message_update",
            "assistantMessageEvent": {
                "type": "text_delta", "contentIndex": 0, "delta": req["message"],
            },
        }) + "\\n")
        sys.stdout.write(json.dumps({"type": "agent_end", "messages": [], "willRetry": False}) + "\\n")
        sys.stdout.write(json.dumps({"type": "agent_settled", "aborted": False}) + "\\n")
        sys.stdout.flush()
    """)

THINKING_THEN_TEXT_PI = textwrap.dedent("""\
    import sys, json
    for line in sys.stdin:
        req = json.loads(line)
        rid = req["id"]
        sys.stdout.write(json.dumps({
            "id": rid, "type": "response", "command": "prompt",
            "success": True, "data": {"disposition": "started"},
        }) + "\\n")
        sys.stdout.flush()
        for delta in ("thinking: ", "let me see..."):
            sys.stdout.write(json.dumps({
                "type": "message_update",
                "assistantMessageEvent": {
                    "type": "thinking_delta", "contentIndex": 0, "delta": delta,
                },
            }) + "\\n")
        for delta in ("answer: ", req["message"]):
            sys.stdout.write(json.dumps({
                "type": "message_update",
                "assistantMessageEvent": {
                    "type": "text_delta", "contentIndex": 0, "delta": delta,
                },
            }) + "\\n")
        sys.stdout.write(json.dumps({"type": "agent_end", "messages": [], "willRetry": False}) + "\\n")
        sys.stdout.write(json.dumps({"type": "agent_settled", "aborted": False}) + "\\n")
        sys.stdout.flush()
    """)

NO_MODEL_PI = textwrap.dedent("""\
    import sys, json
    for line in sys.stdin:
        req = json.loads(line)
        sys.stdout.write(json.dumps({
            "id": req["id"], "type": "response", "command": "prompt",
            "success": False, "error": "No API key found for the selected model.",
        }) + "\\n")
        sys.stdout.flush()
    """)

CRASHING_PI = textwrap.dedent("""\
    import sys
    sys.stdin.readline()
    sys.exit(1)
    """)

GARBAGE_PI = textwrap.dedent("""\
    import sys
    sys.stdin.readline()
    sys.stdout.write("not json\\n")
    sys.stdout.flush()
    sys.stdin.readline()
    """)


def _scripted_pi(records):
    return textwrap.dedent("""\
        import sys, json
        RECORDS = json.loads(%r)
        for line in sys.stdin:
            req = json.loads(line)
            sys.stdout.write(json.dumps({
                "id": req["id"], "type": "response", "command": "prompt",
                "success": True, "data": {"disposition": "started"},
            }) + "\\n")
            for record in RECORDS:
                sys.stdout.write(json.dumps(record) + "\\n")
            sys.stdout.flush()
        """) % json.dumps(records)


def _delta(kind, delta):
    return {"type": "message_update", "assistantMessageEvent": {"type": kind, "delta": delta}}


def _marker(kind):
    return {"type": "message_update", "assistantMessageEvent": {"type": kind}}


SETTLED = {"type": "agent_settled", "aborted": False}


def _fake_pi(tmp_path, name, source):
    path = tmp_path / name
    path.write_text(source)
    return PiRpcBridge(pi_command=sys.executable, extra_args=(str(path),))


def test_send_roundtrip(tmp_path):
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        # ECHO_PI echoes back the exact `message` field it received, which
        # includes the section_id prefix -- proving the roundtrip carries
        # whatever text this bridge actually sends, prefix and all.
        reply = bridge.send("doc-a", "hello", "sec-1", "comment-1")
        assert reply.text == (
            "echo:<doc>doc-a</doc>\n<section_id>sec-1</section_id>\n"
            "<comment_id>comment-1</comment_id>\nhello"
        )
        assert reply.thinking == ""
    finally:
        bridge.restart("doc-a")


def test_section_id_is_prefixed_into_the_outgoing_message(tmp_path):
    # pi's `prompt` command has no field besides `message` that reaches the
    # model (see module docstring) -- section_id must travel as a text
    # prefix inside `message` itself, on every send, not as a sibling field.
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        reply = bridge.send("doc-a", "please fix this", "intro", "comment-1")
        assert reply.text == (
            "echo:<doc>doc-a</doc>\n<section_id>intro</section_id>\n"
            "<comment_id>comment-1</comment_id>\nplease fix this"
        )
    finally:
        bridge.restart("doc-a")


@pytest.mark.parametrize(
    "records, expected",
    [
        pytest.param(
            [_delta("text_delta", "fi"), _delta("text_delta", "rst."), {"type": "tool_execution_start"},
             _delta("text_delta", "I posted"), SETTLED],
            "first." + REPLY_BLOCK_SEPARATOR + "I posted",
            id="tool-event-between-blocks",
        ),
        pytest.param(
            [_marker("text_start"), _delta("text_delta", "first."), _marker("text_end"),
             _marker("text_start"), _delta("text_delta", "I posted"), _marker("text_end"), SETTLED],
            "first." + REPLY_BLOCK_SEPARATOR + "I posted",
            id="real-text-end-then-text-start",
        ),
        pytest.param(
            [_delta("text_delta", "first."), _delta("text_delta", "I posted"), SETTLED],
            "first.I posted",
            id="no-event-between-deltas",
        ),
        pytest.param(
            [_delta("text_delta", "first."), _delta("thinking_delta", "hmm"),
             _delta("text_delta", "I posted"), SETTLED],
            "first." + REPLY_BLOCK_SEPARATOR + "I posted",
            id="thinking-between-blocks",
        ),
        pytest.param(
            [_delta("text_delta", "first.\n"), _marker("text_end"), _marker("text_start"),
             _delta("text_delta", "I posted"), SETTLED],
            "first.\nI posted",
            id="earlier-block-ends-with-newline",
        ),
        pytest.param(
            [_delta("text_delta", "first."), _marker("text_end"), _marker("text_start"),
             _delta("text_delta", "\nI posted"), SETTLED],
            "first.\nI posted",
            id="later-block-starts-with-newline",
        ),
    ],
)
def test_text_blocks_join(tmp_path, records, expected):
    bridge = _fake_pi(tmp_path, "scripted_pi.py", _scripted_pi(records))
    try:
        assert bridge.send("doc-a", "hi", "intro", "comment-1").text == expected
    finally:
        bridge.restart("doc-a")


def test_thinking_delta_accumulated_separately_from_text_delta(tmp_path):
    # adr/0047: thinking_delta chunks build a separate `thinking` string,
    # never mixed into the final-answer `text` string, even though each
    # type's own same-type chunks are flattened together regardless of
    # contentIndex (same simplifying assumption as the pre-existing
    # text_delta accumulation).
    bridge = _fake_pi(tmp_path, "thinking_pi.py", THINKING_THEN_TEXT_PI)
    try:
        reply = bridge.send("doc-a", "hello", "sec-1", "comment-1")
        assert reply.thinking == "thinking: let me see..."
        assert reply.text == "answer: <doc>doc-a</doc>\n<section_id>sec-1</section_id>\n<comment_id>comment-1</comment_id>\nhello"
    finally:
        bridge.restart("doc-a")


def _tool_start(call_id, command, tool_name="bash"):
    return {"type": "tool_execution_start", "toolCallId": call_id, "toolName": tool_name, "args": {"command": command}}


def _tool_end(call_id, is_error=False, tool_name="bash"):
    return {"type": "tool_execution_end", "toolCallId": call_id, "toolName": tool_name, "isError": is_error}


REPLY_COMMAND = "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}'"


@pytest.mark.parametrize(
    "records, expected",
    [
        pytest.param(
            [_tool_start("c1", REPLY_COMMAND), _tool_end("c1"), _delta("text_delta", "I posted"), SETTLED],
            True,
            id="successful-reply-call",
        ),
        pytest.param(
            [_tool_start("c1", REPLY_COMMAND), _tool_end("c1", is_error=True), _delta("text_delta", "x"), SETTLED],
            False,
            id="failed-reply-call",
        ),
        pytest.param(
            [_tool_start("c1", "curl -s -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            False,
            id="reply-call-without-fail-flag",
        ),
        pytest.param(
            [_tool_start("c1", "curl -s --fail-with-body -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            True,
            id="reply-call-with-long-fail-flag",
        ),
        pytest.param(
            [_tool_start("c1", "curl -fsS -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            True,
            id="reply-call-with-fail-flag-in-cluster",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' || true"), _tool_end("c1"), SETTLED],
            False,
            id="exit-code-hidden-by-or-true",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' | jq ."), _tool_end("c1"), SETTLED],
            False,
            id="exit-code-hidden-by-pipe",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}'; echo done"), _tool_end("c1"), SETTLED],
            False,
            id="exit-code-hidden-by-semicolon",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}'\ntrue"), _tool_end("c1"), SETTLED],
            False,
            id="exit-code-hidden-by-newline",
        ),
        pytest.param(
            [_tool_start("c1", "set -o pipefail && curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' | jq ."), _tool_end("c1"), SETTLED],
            True,
            id="pipe-with-pipefail",
        ),
        pytest.param(
            [_tool_start("c1", "cd /tmp && curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            True,
            id="preceded-by-and-chain",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' |& cat"), _tool_end("c1"), SETTLED],
            False,
            id="exit-code-hidden-by-pipe-stderr",
        ),
        pytest.param(
            [_tool_start("c1", "set -o pipefail && curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' |& cat"), _tool_end("c1"), SETTLED],
            True,
            id="pipe-stderr-with-pipefail",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply \\\n  -H 'a: b' \\\n  -d '{}'"), _tool_end("c1"), SETTLED],
            True,
            id="backslash-newline-continuation",
        ),
        pytest.param(
            [_tool_start("c1", "echo start &&\ncurl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            True,
            id="and-then-newline",
        ),
        pytest.param(
            [_tool_start("c1", "set -o pipefail; curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' | jq ."), _tool_end("c1"), SETTLED],
            False,
            id="pipefail-after-semicolon",
        ),
        pytest.param(
            [_tool_start("c1", "curl -sf -X POST http://127.0.0.1:8123/api/reply -d '{}' | tee out -d pipefail"), _tool_end("c1"), SETTLED],
            False,
            id="pipefail-as-argument",
        ),
        pytest.param(
            [_tool_start("c1", "echo -f http://127.0.0.1:8123/api/reply && curl -s -X POST http://127.0.0.1:8123/api/reply -d '{}'"), _tool_end("c1"), SETTLED],
            False,
            id="fail-flag-belongs-to-echo",
        ),
        pytest.param(
            [_tool_start("c1", 'cd /tmp && grep -f pat http://127.0.0.1:8123/api/reply'), _tool_end("c1"), SETTLED],
            False,
            id="non-curl-command-with-endpoint-and-flag",
        ),
        pytest.param(
            [_tool_start("c1", 'curl -s -X POST http://127.0.0.1:8123/api/reply -d -f'), _tool_end("c1"), SETTLED],
            False,
            id="fail-flag-as-data-value",
        ),
        pytest.param(
            [_tool_start("c1", "curl -s -X POST http://127.0.0.1:8123/api/reply -H -f -d '{}'"), _tool_end("c1"), SETTLED],
            False,
            id="fail-flag-as-header-value",
        ),
        pytest.param(
            [_tool_start("c1", 'curl -s http://127.0.0.1:8123/api/reply | grep -f patterns'), _tool_end("c1"), SETTLED],
            False,
            id="fail-flag-belongs-to-grep",
        ),
        pytest.param(
            [_tool_start("c1", "curl -s -X POST http://127.0.0.1:8123/api/reply -d 'a -f b'"), _tool_end("c1"), SETTLED],
            False,
            id="fail-flag-inside-quoted-argument",
        ),
        pytest.param(
            [_tool_start("c1", "curl -s -X POST http://127.0.0.1:8123/api/reply -d 'unbalanced"), _tool_end("c1"), SETTLED],
            False,
            id="unparsable-command",
        ),
        pytest.param(
            [_tool_start("c1", "curl http://127.0.0.1:8123/api/agents.md"), _tool_end("c1"), SETTLED],
            False,
            id="other-command",
        ),
        pytest.param(
            [_tool_start("c1", REPLY_COMMAND, tool_name="read"), _tool_end("c1", tool_name="read"), SETTLED],
            False,
            id="not-a-bash-tool",
        ),
        pytest.param([_delta("text_delta", "plain answer"), SETTLED], False, id="no-tool-calls"),
    ],
)
def test_reply_posted_by_pi_itself_is_reported(tmp_path, records, expected):
    bridge = _fake_pi(tmp_path, "scripted_pi.py", _scripted_pi(records))
    try:
        assert bridge.send("doc-a", "hi", "intro", "comment-1").posted_own_reply is expected
    finally:
        bridge.restart("doc-a")


def test_same_process_reused_across_sends(tmp_path):
    # ADR 0044: one persistent process per doc, not one per comment -- a
    # session that only replies once per invocation would prove this wrong.
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "first", "sec-1", "comment-1")
        pid_after_first = bridge._sessions["doc-a"].process.pid
        bridge.send("doc-a", "second", "sec-1", "comment-1")
        pid_after_second = bridge._sessions["doc-a"].process.pid
        assert pid_after_first == pid_after_second
    finally:
        bridge.restart("doc-a")


def test_independent_sessions_per_doc(tmp_path):
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "x", "sec-1", "comment-1")
        bridge.send("doc-b", "y", "sec-1", "comment-1")
        assert bridge._sessions["doc-a"].process.pid != bridge._sessions["doc-b"].process.pid
    finally:
        bridge.restart("doc-a")
        bridge.restart("doc-b")


def test_success_false_response_is_a_reply_not_a_crash(tmp_path):
    # A model-not-configured-style rejection is pi's own, well-formed answer
    # to the prompt -- surfaced as reply text, the session stays usable.
    bridge = _fake_pi(tmp_path, "no_model_pi.py", NO_MODEL_PI)
    try:
        reply = bridge.send("doc-g", "hello", "sec-1", "comment-1")
        assert reply.text == "pi error: No API key found for the selected model."
        assert reply.thinking == ""
        assert not bridge.is_paused("doc-g")
    finally:
        bridge.restart("doc-g")


def test_crashed_process_pauses_and_raises(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-c", "boom", "sec-1", "comment-1")
    assert bridge.is_paused("doc-c")


def test_paused_session_never_silently_restarts(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "boom", "sec-1", "comment-1")
    # Calling send() again without restart() must not quietly spin up a new
    # process -- it must keep refusing.
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "again", "sec-1", "comment-1")
    assert bridge.is_paused("doc-d")


def test_restart_clears_pause_and_starts_fresh_session(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-e", "boom", "sec-1", "comment-1")
    assert bridge.is_paused("doc-e")

    bridge.restart("doc-e")
    assert not bridge.is_paused("doc-e")
    assert "doc-e" not in bridge._sessions  # next send() starts lazily


def test_garbage_stdout_counts_as_a_crash(tmp_path):
    bridge = _fake_pi(tmp_path, "garbage_pi.py", GARBAGE_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-f", "hello", "sec-1", "comment-1")
    assert bridge.is_paused("doc-f")


def test_skill_prompt_path_appended_to_argv(tmp_path):
    # ADR 0044's pi-skill-prompt wiring: --append-system-prompt <text> must
    # reach every spawned subprocess's argv when configured -- as the file's
    # own content (no HUB_URL_PLACEHOLDER here), not the path.
    prompt_path = tmp_path / "pi_skill_prompt.md"
    prompt_path.write_text("be concise")
    bridge = PiRpcBridge(pi_command=sys.executable, extra_args=(), skill_prompt_path=prompt_path)
    assert bridge._argv[-2:] == ["--append-system-prompt", "be concise"]


def test_skill_prompt_hub_url_placeholder_substituted(tmp_path):
    # The hub-address portability fix: pi_skill_prompt.md's HUB_URL_PLACEHOLDER
    # must become this bridge's own configured hub_url (BridgeConfig.hub_url /
    # PI_BRIDGE_HUB_URL), not a hardcoded localhost -- so pi's own curl calls
    # to GET /api/agents.md reach the hub even when bridge and pi subprocess
    # run in different network namespaces/containers.
    prompt_path = tmp_path / "pi_skill_prompt.md"
    prompt_path.write_text(f"fetch {HUB_URL_PLACEHOLDER}/api/agents.md")
    bridge = PiRpcBridge(
        pi_command=sys.executable,
        extra_args=(),
        skill_prompt_path=prompt_path,
        hub_url="http://10.0.0.5:9999",
    )
    assert bridge._argv[-2:] == ["--append-system-prompt", "fetch http://10.0.0.5:9999/api/agents.md"]


def test_skill_prompt_default_hub_url_matches_bridge_config_default(tmp_path):
    # hub_url's own default here must match BridgeConfig.hub_url's default
    # (scripts/bridges/config.py) -- the two are only ever wired together by
    # scripts/pi_bridge.py passing hub_url=config.hub_url explicitly, so
    # nothing else enforces they agree.
    prompt_path = tmp_path / "pi_skill_prompt.md"
    prompt_path.write_text(HUB_URL_PLACEHOLDER)
    bridge = PiRpcBridge(pi_command=sys.executable, extra_args=(), skill_prompt_path=prompt_path)
    assert bridge._argv[-2:] == ["--append-system-prompt", "http://127.0.0.1:7010"]


def test_skill_prompt_path_omitted_when_not_configured(tmp_path):
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    assert "--append-system-prompt" not in bridge._argv


def test_missing_skill_prompt_path_raises_at_construction(tmp_path):
    missing_path = tmp_path / "does-not-exist.md"
    with pytest.raises(ValueError, match=str(missing_path)):
        PiRpcBridge(pi_command=sys.executable, extra_args=(), skill_prompt_path=missing_path)


def test_unstartable_command_raises_bridge_crashed_not_a_raw_os_error(tmp_path):
    # The real failure this guards: PI_BRIDGE_PI_COMMAND resolving to a
    # binary name that isn't on PATH. subprocess.Popen itself never gets far
    # enough to produce a process, so this must not be allowed to propagate
    # as a raw FileNotFoundError/OSError -- that would kill the whole daemon
    # (every doc in every watched group) instead of pausing just this one.
    missing_command = str(tmp_path / "definitely-not-a-real-pi-binary")
    bridge = PiRpcBridge(pi_command=missing_command, extra_args=())

    with pytest.raises(BridgeCrashed) as excinfo:
        bridge.send("doc-h", "hello", "sec-1", "comment-1")

    # The message must be useful for diagnosing *which* command failed.
    assert missing_command in str(excinfo.value)


FAKE_PI_DELAY_SECONDS = 0.05
LOCK_HELD_DEADLINE_SECONDS = 5
LOCK_POLL_SECONDS = 0.005
LOGGED_SECONDS_PRECISION = 10**-LOGGED_SECONDS_DECIMALS
ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE = 2
LOGGED_DIFFERENCE_MARGIN = ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE * LOGGED_SECONDS_PRECISION
DELAYS_BEFORE_THE_AGENT_SETTLES = 2

SLOW_PI = textwrap.dedent("""\
    import sys, json, time
    RESPONSE_DELAY = RUN_DELAY = DELAY_PLACEHOLDER
    for line in sys.stdin:
        req = json.loads(line)
        time.sleep(RESPONSE_DELAY)
        sys.stdout.write(json.dumps({
            "id": req["id"], "type": "response", "command": "prompt",
            "success": True, "data": {"disposition": "started"},
        }) + "\\n")
        sys.stdout.flush()
        time.sleep(RUN_DELAY)
        sys.stdout.write(json.dumps({"type": "agent_settled", "aborted": False}) + "\\n")
        sys.stdout.flush()
    """).replace("DELAY_PLACEHOLDER", repr(FAKE_PI_DELAY_SECONDS))


def _timing_fields(caplog):
    messages = [r.getMessage() for r in caplog.records if "send timing" in r.getMessage()]
    assert messages
    return dict(part.split("=") for part in messages[-1].split("send timing ")[1].split())


def _seconds(fields, key):
    return float(fields[key].rstrip("s"))


def test_adr_0044_send_logs_durations_and_spawn_flag(tmp_path, caplog):
    bridge = _fake_pi(tmp_path, "slow_pi.py", SLOW_PI)
    caplog.set_level("INFO", logger=LOGGER_NAME)
    try:
        bridge.send("doc-t", "hello", "sec-1", "comment-1")
        first = _timing_fields(caplog)
        bridge.send("doc-t", "again", "sec-1", "comment-1")
        second = _timing_fields(caplog)
    finally:
        bridge.restart("doc-t")

    assert first["spawned_process"] == "True"
    assert second["spawned_process"] == "False"
    for fields in (first, second):
        assert _seconds(fields, "first_record") >= FAKE_PI_DELAY_SECONDS
        assert _seconds(fields, "response") >= FAKE_PI_DELAY_SECONDS
        settled_delay = DELAYS_BEFORE_THE_AGENT_SETTLES * FAKE_PI_DELAY_SECONDS
        assert _seconds(fields, "agent_settled") >= settled_delay - LOGGED_DIFFERENCE_MARGIN
        assert _seconds(fields, "agent_settled") >= _seconds(fields, "response")
        assert _seconds(fields, "total") >= _seconds(fields, "agent_settled")


def test_crashed_send_logs_timing_with_unreached_stages(tmp_path, caplog):
    bridge = _fake_pi(tmp_path, "crash_pi.py", "import sys\nsys.stdin.readline()\n")
    caplog.set_level("INFO", logger=LOGGER_NAME)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-u", "hello", "sec-1", "comment-1")

    fields = _timing_fields(caplog)
    assert fields["agent_settled"] == "n/a"
    assert fields["spawned_process"] == "True"


def test_send_logs_lock_wait_when_another_send_holds_the_lock(tmp_path, caplog):
    bridge = _fake_pi(tmp_path, "slow_pi.py", SLOW_PI)
    caplog.set_level("INFO", logger=LOGGER_NAME)
    first = threading.Thread(target=bridge.send, args=("doc-w1", "hello", "sec-1", "comment-1"))
    try:
        first.start()
        deadline = time.monotonic() + LOCK_HELD_DEADLINE_SECONDS
        while not bridge._lock.locked() and time.monotonic() < deadline:
            time.sleep(LOCK_POLL_SECONDS)
        bridge.send("doc-w2", "again", "sec-1", "comment-1")
        first.join()
        waited = _timing_fields(caplog)
    finally:
        bridge.restart("doc-w1")
        bridge.restart("doc-w2")

    assert _seconds(waited, "lock_wait") > 0
    assert _seconds(waited, "lock_wait") >= FAKE_PI_DELAY_SECONDS


def test_uncontended_send_logs_a_near_zero_lock_wait(tmp_path, caplog):
    bridge = _fake_pi(tmp_path, "slow_pi.py", SLOW_PI)
    caplog.set_level("INFO", logger=LOGGER_NAME)
    try:
        bridge.send("doc-w3", "hello", "sec-1", "comment-1")
        fields = _timing_fields(caplog)
    finally:
        bridge.restart("doc-w3")

    assert _seconds(fields, "lock_wait") < FAKE_PI_DELAY_SECONDS


def test_paused_send_logs_timing_with_lock_wait(tmp_path, caplog):
    bridge = _fake_pi(tmp_path, "crash_pi.py", "import sys\nsys.stdin.readline()\n")
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-w4", "hello", "sec-1", "comment-1")
    caplog.set_level("INFO", logger=LOGGER_NAME)
    caplog.clear()
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-w4", "again", "sec-1", "comment-1")

    assert "lock_wait" in _timing_fields(caplog)


def test_default_skill_prompt_tells_pi_to_send_comment_id():
    prompt = Path(__file__).resolve().parent.joinpath("pi_skill_prompt.md").read_text()
    assert "comment_id" in prompt


REPLY_COMMAND = "curl -f -X POST http://hub/api/reply"
REPLY_TOOL_CALL = {"type": "toolCall", "id": "call-1", "name": "bash", "arguments": {"command": REPLY_COMMAND}}


def _tool_call_end(tool_call):
    return {
        "type": "message_update",
        "assistantMessageEvent": {"type": "toolcall_end", "contentIndex": 1, "toolCall": tool_call},
    }


def _send_collecting_order(tmp_path, records):
    bridge = _fake_pi(tmp_path, "ordered_pi.py", _scripted_pi(records))
    posted: list[str] = []
    try:
        reply = bridge.send("doc-a", "hi", "intro", "comment-1", post_thinking=posted.append)
    finally:
        bridge.restart("doc-a")
    return reply, posted


def test_adr_0047_thinking_is_handed_over_before_pi_executes_its_own_reply_call(tmp_path):
    records = [
        _delta("thinking_delta", "let me "), _delta("thinking_delta", "see"),
        _tool_call_end(REPLY_TOOL_CALL),
        _tool_start("call-1", REPLY_COMMAND),
        {"type": "tool_execution_end", "toolCallId": "call-1"},
        SETTLED,
    ]
    reply, posted = _send_collecting_order(tmp_path, records)
    assert posted == ["let me see"]
    assert reply.thinking == ""
    assert reply.posted_own_reply is True


def test_adr_0047_thinking_after_pi_own_reply_is_not_posted_a_second_time(tmp_path):
    records = [
        _delta("thinking_delta", "before"),
        _tool_call_end(REPLY_TOOL_CALL),
        _delta("thinking_delta", "after"),
        SETTLED,
    ]
    reply, posted = _send_collecting_order(tmp_path, records)
    assert posted == ["before"]
    assert reply.thinking == ""


def test_adr_0047_thinking_stays_in_the_reply_when_pi_makes_no_reply_call(tmp_path):
    other_call = {"type": "toolCall", "id": "c", "name": "bash", "arguments": {"command": "ls"}}
    records = [_delta("thinking_delta", "hmm"), _tool_call_end(other_call), _delta("text_delta", "ok"), SETTLED]
    reply, posted = _send_collecting_order(tmp_path, records)
    assert posted == []
    assert reply.thinking == "hmm"
    assert reply.text == "ok"


def test_adr_0047_a_failing_thinking_post_does_not_cut_the_turn_short(tmp_path):
    records = [
        _delta("thinking_delta", "hmm"),
        _tool_call_end(REPLY_TOOL_CALL),
        _tool_start("call-1", REPLY_COMMAND),
        {"type": "tool_execution_end", "toolCallId": "call-1"},
        _delta("text_delta", "done"),
        SETTLED,
    ]
    bridge = _fake_pi(tmp_path, "failing_post_pi.py", _scripted_pi(records))

    def failing_post(thinking):
        raise RuntimeError("hub down")

    try:
        first = bridge.send("doc-a", "one", "intro", "c-1", post_thinking=failing_post)
        second = bridge.send("doc-a", "two", "intro", "c-2", post_thinking=failing_post)
    finally:
        bridge.restart("doc-a")
    assert (first.text, first.posted_own_reply) == ("done", True)
    assert (second.text, second.posted_own_reply) == ("done", True)
