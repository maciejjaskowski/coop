"""Tests for collect_metrics.py's ADR 0027 polling collector: version-cursor
advancing, dedup across repeated runs, and graceful skip on a missing or
ambiguous transcript glob.

Not part of the main pytest suite (see agents/TESTING.md "Hook scripts" --
scripts outside the pytest-collected tests/ tree, the same established
precedent that put the now-deleted .claude/hooks/test_stop_metrics.py
alongside its own script). Run directly:
`.venv/bin/python -m pytest scripts/test_collect_metrics.py`.
"""
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _load_collect_metrics(tmp_path, monkeypatch, session_root):
    """(Re)imports storage/metrics_common/collect_metrics with DATA_DIR bound
    to this test's own tmp dir -- DATA_DIR is resolved at each module's
    import time, so a plain monkeypatch of os.environ isn't enough once
    another test has already imported them first."""
    monkeypatch.setenv("INTERACTIVE_DOCS_DATA", str(tmp_path / "data"))
    import interactive_docs.storage as storage
    import metrics_common
    import collect_metrics

    importlib.reload(storage)
    importlib.reload(metrics_common)
    importlib.reload(collect_metrics)
    monkeypatch.setattr(collect_metrics, "SESSION_STORAGE_ROOT", session_root)
    return collect_metrics


def _write_doc(tmp_path, slug, version, comment_ts):
    doc_dir = tmp_path / "data" / slug
    doc_dir.mkdir(parents=True, exist_ok=True)
    (doc_dir / "state.json").write_text(json.dumps({
        "version": version,
        "sections": [{"comments": [{"ts": comment_ts}]}],
    }), encoding="utf-8")


def _write_listeners(tmp_path, slug, agent_ids):
    doc_dir = tmp_path / "data" / slug
    doc_dir.mkdir(parents=True, exist_ok=True)
    (doc_dir / "listeners.json").write_text(json.dumps([
        {"agent_id": a, "registered_at": "2026-01-01T00:00:00"} for a in agent_ids
    ]), encoding="utf-8")


def _write_transcript(session_root, project_dir, filename, entries):
    proj = session_root / project_dir
    proj.mkdir(parents=True, exist_ok=True)
    (proj / filename).write_text(
        "\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8"
    )


def _tool_use_entry(tool_use_id, file_path, ts):
    return {"type": "assistant", "timestamp": ts, "message": {"content": [{
        "type": "tool_use", "id": tool_use_id, "name": "Edit",
        "input": {"file_path": file_path},
    }]}}


def _tool_result_entry(tool_use_id, ts):
    return {"type": "user", "timestamp": ts, "message": {"content": [{
        "type": "tool_result", "tool_use_id": tool_use_id, "content": "ok",
    }]}}


def test_version_cursor_advances_and_emits_once(tmp_path, monkeypatch):
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-a"])
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ])

    cursor = {}
    cm._process_doc("doc1", cursor)
    assert cursor["version"] == 1

    metrics_file = tmp_path / "data" / "_agents" / "agent-a" / "metrics.jsonl"
    lines = [json.loads(line) for line in metrics_file.read_text().splitlines()]
    assert len(lines) == 1
    assert lines[0]["ack_latency_ms"] == 1500

    # A second run with the same (unchanged) version is a no-op: the doc's
    # version comparison short-circuits before any listener/transcript work.
    cm._process_doc("doc1", cursor)
    lines_after = metrics_file.read_text().splitlines()
    assert len(lines_after) == 1


def test_dedup_skips_already_recorded_comment_on_version_bump(tmp_path, monkeypatch):
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    comment_ts = "2026-01-01T00:00:00+00:00"
    _write_doc(tmp_path, "doc1", version=1, comment_ts=comment_ts)
    _write_listeners(tmp_path, "doc1", ["agent-a"])
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ])

    cursor = {}
    cm._process_doc("doc1", cursor)
    metrics_file = tmp_path / "data" / "_agents" / "agent-a" / "metrics.jsonl"
    assert len(metrics_file.read_text().splitlines()) == 1

    # Doc's version advances again but the latest comment is unchanged --
    # the per-agent last_comment_ts cursor must prevent a duplicate line.
    _write_doc(tmp_path, "doc1", version=2, comment_ts=comment_ts)
    cm._process_doc("doc1", cursor)
    assert cursor["version"] == 2
    assert len(metrics_file.read_text().splitlines()) == 1


def test_version_cursor_held_back_when_transcript_lacks_write_yet(tmp_path, monkeypatch):
    """A transcript that exists but doesn't yet contain the matching write
    (ordinary polling-cadence lag) must not let the version cursor advance
    -- unlike a missing/ambiguous transcript, this case is retried, not
    permanently given up on."""
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-a"])
    # Transcript exists but has no write yet -- as if the agent's own write
    # hadn't been flushed to the transcript by the time this poll ran.
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [])

    cursor = {}
    cm._process_doc("doc1", cursor)
    assert "version" not in cursor
    metrics_file = tmp_path / "data" / "_agents" / "agent-a" / "metrics.jsonl"
    assert not metrics_file.exists()

    # The write shows up by the next poll -- same version, so _process_doc
    # must still retry it instead of treating the version as already seen.
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ])
    cm._process_doc("doc1", cursor)
    assert cursor["version"] == 1
    lines = [json.loads(line) for line in metrics_file.read_text().splitlines()]
    assert len(lines) == 1


def test_skips_agent_with_no_matching_transcript(tmp_path, monkeypatch):
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-missing"])
    # No transcript file written anywhere under session_root.

    cursor = {}
    cm._process_doc("doc1", cursor)  # must not raise
    assert cursor["version"] == 1
    assert not (tmp_path / "data" / "_agents" / "agent-missing").exists()


def test_skips_agent_with_ambiguous_transcript(tmp_path, monkeypatch):
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-dup"])
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    entries = [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ]
    # Same agent_id-named transcript file appears under two different
    # project subdirectories -- an ambiguous match, not guessed at.
    _write_transcript(session_root, "proj1", "agent-dup.jsonl", entries)
    _write_transcript(session_root, "proj2", "agent-dup.jsonl", entries)

    cursor = {}
    cm._process_doc("doc1", cursor)  # must not raise
    assert cursor["version"] == 1
    assert not (tmp_path / "data" / "_agents" / "agent-dup").exists()


def test_latest_comment_ts_handles_mixed_naive_and_aware_timestamps(tmp_path, monkeypatch):
    """A doc whose comments mix a bare `ts` (no offset -- the common case
    written by the browser) with an explicit-offset one must not crash the
    naive/aware datetime comparison; the max must still come out correct
    once both are treated as UTC."""
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    doc_dir = tmp_path / "data" / "doc1"
    doc_dir.mkdir(parents=True, exist_ok=True)
    (doc_dir / "state.json").write_text(json.dumps({
        "version": 1,
        "sections": [{"comments": [
            {"ts": "2026-01-01T00:00:00"},
            {"ts": "2026-01-02T00:00:00+00:00"},
        ]}],
    }), encoding="utf-8")

    comment_dt = cm._latest_comment_ts(str(doc_dir / "state.json"))
    assert comment_dt is not None
    assert comment_dt.isoformat() == "2026-01-02T00:00:00+00:00"

    _write_listeners(tmp_path, "doc1", ["agent-a"])
    file_path = str(doc_dir / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-02T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-02T00:00:01.500000Z"),
    ])

    cursor = {}
    cm._process_doc("doc1", cursor)  # must not raise TypeError
    assert cursor["version"] == 1


def test_tokens_come_from_configured_token_usage_source(tmp_path, monkeypatch):
    """ADR 0032: collect_metrics.py reads tokens through
    storage._token_usage_source(), not by scanning transcript `usage`
    fields directly."""
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-a"])
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ])

    from interactive_docs.token_usage import TokenUsage

    class _FakeSource:
        def usage_for_session(self, session_id, start, end):
            assert session_id == "agent-a"
            return TokenUsage(
                input_tokens=7, output_tokens=3,
                cache_read_input_tokens=0, cache_creation_input_tokens=0,
            )

    monkeypatch.setattr(cm.storage, "_token_usage_source", lambda: _FakeSource())

    cursor = {}
    cm._process_doc("doc1", cursor)

    metrics_file = tmp_path / "data" / "_agents" / "agent-a" / "metrics.jsonl"
    lines = [json.loads(line) for line in metrics_file.read_text().splitlines()]
    assert lines[0]["tokens"]["total_tokens"] == 10


def test_no_tokens_recorded_when_no_token_usage_source_configured(tmp_path, monkeypatch):
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "doc1", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_listeners(tmp_path, "doc1", ["agent-a"])
    file_path = str(tmp_path / "data" / "doc1" / "state.json")
    _write_transcript(session_root, "proj1", "agent-a.jsonl", [
        _tool_use_entry("toolu_1", file_path, "2026-01-01T00:00:01.000000Z"),
        _tool_result_entry("toolu_1", "2026-01-01T00:00:01.500000Z"),
    ])

    cursor = {}
    cm._process_doc("doc1", cursor)

    metrics_file = tmp_path / "data" / "_agents" / "agent-a" / "metrics.jsonl"
    lines = [json.loads(line) for line in metrics_file.read_text().splitlines()]
    assert "tokens" not in lines[0]


def test_main_continues_past_a_doc_that_raises(tmp_path, monkeypatch):
    """One doc's _process_doc raising must not stop main() from writing the
    cursor for docs that sort after it -- a single bad doc must not block
    metrics collection for every doc processed later in the same run."""
    session_root = tmp_path / "sessions"
    cm = _load_collect_metrics(tmp_path, monkeypatch, session_root)

    _write_doc(tmp_path, "a-bad-doc", version=1, comment_ts="2026-01-01T00:00:00+00:00")
    _write_doc(tmp_path, "z-good-doc", version=1, comment_ts="2026-01-01T00:00:00+00:00")

    real_process_doc = cm._process_doc

    def _boom(slug, cursor):
        if slug == "a-bad-doc":
            raise TypeError("can't compare offset-naive and offset-aware datetimes")
        return real_process_doc(slug, cursor)

    monkeypatch.setattr(cm, "_process_doc", _boom)

    cm.main()  # must not raise

    good_cursor = cm.read_json(cm._collector_cursor_path("z-good-doc"), {})
    assert good_cursor.get("version") == 1
