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
import os
import sys
import textwrap

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from bridges.base import BridgeCrashed  # noqa: E402
from bridges.pi_rpc import HUB_URL_PLACEHOLDER, PiRpcBridge  # noqa: E402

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
        reply = bridge.send("doc-a", "hello", "sec-1")
        assert reply.text == "echo:<section_id>sec-1</section_id>\nhello"
        assert reply.thinking == ""
    finally:
        bridge.restart("doc-a")


def test_section_id_is_prefixed_into_the_outgoing_message(tmp_path):
    # pi's `prompt` command has no field besides `message` that reaches the
    # model (see module docstring) -- section_id must travel as a text
    # prefix inside `message` itself, on every send, not as a sibling field.
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        reply = bridge.send("doc-a", "please fix this", "intro")
        assert reply.text == "echo:<section_id>intro</section_id>\nplease fix this"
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
        reply = bridge.send("doc-a", "hello", "sec-1")
        assert reply.thinking == "thinking: let me see..."
        assert reply.text == "answer: <section_id>sec-1</section_id>\nhello"
    finally:
        bridge.restart("doc-a")


def test_same_process_reused_across_sends(tmp_path):
    # ADR 0044: one persistent process per doc, not one per comment -- a
    # session that only replies once per invocation would prove this wrong.
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "first", "sec-1")
        pid_after_first = bridge._sessions["doc-a"].process.pid
        bridge.send("doc-a", "second", "sec-1")
        pid_after_second = bridge._sessions["doc-a"].process.pid
        assert pid_after_first == pid_after_second
    finally:
        bridge.restart("doc-a")


def test_independent_sessions_per_doc(tmp_path):
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "x", "sec-1")
        bridge.send("doc-b", "y", "sec-1")
        assert bridge._sessions["doc-a"].process.pid != bridge._sessions["doc-b"].process.pid
    finally:
        bridge.restart("doc-a")
        bridge.restart("doc-b")


def test_success_false_response_is_a_reply_not_a_crash(tmp_path):
    # A model-not-configured-style rejection is pi's own, well-formed answer
    # to the prompt -- surfaced as reply text, the session stays usable.
    bridge = _fake_pi(tmp_path, "no_model_pi.py", NO_MODEL_PI)
    try:
        reply = bridge.send("doc-g", "hello", "sec-1")
        assert reply.text == "pi error: No API key found for the selected model."
        assert reply.thinking == ""
        assert not bridge.is_paused("doc-g")
    finally:
        bridge.restart("doc-g")


def test_crashed_process_pauses_and_raises(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-c", "boom", "sec-1")
    assert bridge.is_paused("doc-c")


def test_paused_session_never_silently_restarts(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "boom", "sec-1")
    # Calling send() again without restart() must not quietly spin up a new
    # process -- it must keep refusing.
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "again", "sec-1")
    assert bridge.is_paused("doc-d")


def test_restart_clears_pause_and_starts_fresh_session(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-e", "boom", "sec-1")
    assert bridge.is_paused("doc-e")

    bridge.restart("doc-e")
    assert not bridge.is_paused("doc-e")
    assert "doc-e" not in bridge._sessions  # next send() starts lazily


def test_garbage_stdout_counts_as_a_crash(tmp_path):
    bridge = _fake_pi(tmp_path, "garbage_pi.py", GARBAGE_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-f", "hello", "sec-1")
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
        bridge.send("doc-h", "hello", "sec-1")

    # The message must be useful for diagnosing *which* command failed.
    assert missing_command in str(excinfo.value)
