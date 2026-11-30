"""Tests for bridges/pi_rpc.py's persistent-per-doc-subprocess bridge (ADR
0044). Not part of the main pytest suite (see agents/TESTING.md "Standalone
operational scripts" -- same precedent as scripts/test_collect_metrics.py):
run directly with `.venv/bin/python -m pytest scripts/bridges/`.

No real `pi` binary is used or required -- a tiny fake Python script stands
in for it (ADR 0044's "fake, don't require pi installed" constraint),
exercising the real `subprocess.Popen` plumbing end to end: real pipes,
real JSON lines, real process exit codes.
"""
import os
import sys
import textwrap

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from bridges.base import BridgeCrashed  # noqa: E402
from bridges.pi_rpc import PiRpcBridge  # noqa: E402

ECHO_PI = textwrap.dedent("""\
    import sys, json
    for line in sys.stdin:
        req = json.loads(line)
        sys.stdout.write(json.dumps({"text": "echo:" + req["text"]}) + "\\n")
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
        assert bridge.send("doc-a", "hello") == "echo:hello"
    finally:
        bridge.restart("doc-a")


def test_same_process_reused_across_sends(tmp_path):
    # ADR 0044: one persistent process per doc, not one per comment -- a
    # session that only replies once per invocation would prove this wrong.
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "first")
        pid_after_first = bridge._sessions["doc-a"].process.pid
        bridge.send("doc-a", "second")
        pid_after_second = bridge._sessions["doc-a"].process.pid
        assert pid_after_first == pid_after_second
    finally:
        bridge.restart("doc-a")


def test_independent_sessions_per_doc(tmp_path):
    bridge = _fake_pi(tmp_path, "echo_pi.py", ECHO_PI)
    try:
        bridge.send("doc-a", "x")
        bridge.send("doc-b", "y")
        assert bridge._sessions["doc-a"].process.pid != bridge._sessions["doc-b"].process.pid
    finally:
        bridge.restart("doc-a")
        bridge.restart("doc-b")


def test_crashed_process_pauses_and_raises(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-c", "boom")
    assert bridge.is_paused("doc-c")


def test_paused_session_never_silently_restarts(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "boom")
    # Calling send() again without restart() must not quietly spin up a new
    # process -- it must keep refusing.
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-d", "again")
    assert bridge.is_paused("doc-d")


def test_restart_clears_pause_and_starts_fresh_session(tmp_path):
    bridge = _fake_pi(tmp_path, "crashing_pi.py", CRASHING_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-e", "boom")
    assert bridge.is_paused("doc-e")

    bridge.restart("doc-e")
    assert not bridge.is_paused("doc-e")
    assert "doc-e" not in bridge._sessions  # next send() starts lazily


def test_garbage_stdout_counts_as_a_crash(tmp_path):
    bridge = _fake_pi(tmp_path, "garbage_pi.py", GARBAGE_PI)
    with pytest.raises(BridgeCrashed):
        bridge.send("doc-f", "hello")
    assert bridge.is_paused("doc-f")
