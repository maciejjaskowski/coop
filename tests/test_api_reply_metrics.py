"""POST /api/reply, /api/section, and /api/item record their own metric
line synchronously (ADR 0031) -- the API-origin counterpart to
scripts/collect_metrics.py's transcript scan (ADR 0027), for a write these
endpoints make themselves that no transcript-based write detection could
ever see.
"""
import json
import time
from datetime import datetime, timezone

import pytest

from interactive_docs import storage
from interactive_docs.models import CommentEntry


def _metrics_lines(agent_id: str) -> list[dict[str, object]]:
    path = storage.DATA_DIR / "_agents" / agent_id / "metrics.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _land_comment(doc: str, section_id: str, text: str) -> None:
    # /api/comment only appends to comments.jsonl (ADR 0006) -- a comment
    # only lands inside state.json's own `comments` array when a reacting
    # agent mirrors it there itself (SKILL.md step 2, ADR 0004 write 1).
    # _latest_comment_ts (storage.py, ADR 0027/0031) reads that mirrored
    # copy, so tests write it directly the same way an agent would.
    state = storage.load_doc_state(doc)
    assert state is not None
    target = storage.find_target(state, section_id)
    assert target is not None
    target.comments.append(CommentEntry(id="c1", text=text, ts=datetime.now(timezone.utc).isoformat(timespec="seconds")))
    state.version = (state.version or 0) + 1
    storage.write_doc_state(doc, state)


def test_post_reply_records_a_metric_line_when_agent_id_given(client, doc):
    _land_comment(doc, "general", "hi")

    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "hello back", "agent_id": "agent-a"},
    )
    assert response.status_code == 200

    lines = _metrics_lines("agent-a")
    assert len(lines) == 1
    line = lines[0]
    assert line["type"] == "metric"
    assert line["doc"] == doc
    assert line["agent_id"] == "agent-a"
    assert line["source"] == "api"
    assert isinstance(line["ack_latency_ms"], int)
    assert line["ack_latency_ms"] == line["final_latency_ms"]
    assert line["ack_latency_ms"] >= 0
    assert "tokens" not in line
    assert "compressed_since_last" not in line


@pytest.mark.parametrize("tz", ["UTC", "Europe/Warsaw", "America/New_York"])
def test_ack_latency_is_independent_of_the_machine_timezone(client, doc, monkeypatch, tz):
    # Comment stamps are timezone-aware UTC (routes_comments.py) and naive
    # ones are read as UTC (ADR 0027); latency must never pick up the
    # machine's local UTC offset (previously ~ -1h/-5h on a non-UTC host).
    monkeypatch.setenv("TZ", tz)
    time.tzset()
    try:
        _land_comment(doc, "general", "hi")
        response = client.post(
            "/api/reply",
            json={"doc": doc, "section_id": "general", "text": "hello back", "agent_id": "agent-tz"},
        )
        assert response.status_code == 200
        (line,) = _metrics_lines("agent-tz")
        assert 0 <= line["ack_latency_ms"] < 60_000
    finally:
        monkeypatch.undo()
        time.tzset()


def test_post_reply_records_nothing_without_agent_id(client, doc):
    _land_comment(doc, "general", "hi")

    response = client.post("/api/reply", json={"doc": doc, "section_id": "general", "text": "hello back"})
    assert response.status_code == 200
    assert not (storage.DATA_DIR / "_agents").exists()


def test_post_reply_records_nothing_without_any_comment_yet(client, doc):
    # No comment has ever landed on this doc -- no anchor to measure latency
    # against, same "accepted gap" treatment as the transcript path.
    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "hello", "agent_id": "agent-a"},
    )
    assert response.status_code == 200
    assert _metrics_lines("agent-a") == []


def test_post_reply_rejects_unsafe_agent_id_silently(client, doc):
    _land_comment(doc, "general", "hi")

    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "hello", "agent_id": "../escape"},
    )
    assert response.status_code == 200
    # Must never create a file outside _agents/ via a path-traversing agent_id.
    assert not (storage.DATA_DIR / "_agents" / "escape").exists()
    agents_dir = storage.DATA_DIR / "_agents"
    assert not agents_dir.exists() or not any(agents_dir.iterdir())


def test_post_section_records_a_metric_line(client, doc):
    _land_comment(doc, "general", "new section please")

    response = client.post(
        "/api/section", json={"doc": doc, "title": "New Section", "agent_id": "agent-a"}
    )
    assert response.status_code == 200

    lines = _metrics_lines("agent-a")
    assert len(lines) == 1
    assert lines[0]["doc"] == doc
    assert lines[0]["source"] == "api"


def test_post_item_records_a_metric_line(client, doc):
    _land_comment(doc, "general", "new item please")

    response = client.post(
        "/api/item",
        json={"doc": doc, "parent_id": "general", "title": "New Item", "agent_id": "agent-a"},
    )
    assert response.status_code == 200

    lines = _metrics_lines("agent-a")
    assert len(lines) == 1
    assert lines[0]["doc"] == doc
    assert lines[0]["source"] == "api"


def test_post_reply_records_tokens_when_a_token_usage_source_is_configured(client, doc, monkeypatch):
    """ADR 0032: tokens come from whatever TokenUsageSource is configured,
    resolving ADR 0031's "tokens not recorded by this path" caveat for the
    general case."""
    from interactive_docs import storage
    from interactive_docs.token_usage import TokenUsage

    class _FakeSource:
        def usage_for_session(self, session_id, start, end):
            assert session_id == "agent-a"
            return TokenUsage(
                input_tokens=10, output_tokens=20,
                cache_read_input_tokens=0, cache_creation_input_tokens=0,
            )

    monkeypatch.setattr(storage, "token_usage_source", lambda: _FakeSource())
    _land_comment(doc, "general", "hi")

    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "hello back", "agent_id": "agent-a"},
    )
    assert response.status_code == 200

    lines = _metrics_lines("agent-a")
    assert lines[0]["tokens"] == {
        "input_tokens": 10, "output_tokens": 20,
        "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0,
        "total_tokens": 30,
    }


def test_post_reply_metric_is_readable_through_get_api_metrics(client, doc):
    _land_comment(doc, "general", "hi")
    client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "hello back", "agent_id": "agent-a"},
    )

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    assert body["agents"]["agent-a"]["metric_count"] == 1
    assert body["agents"]["agent-a"]["latest"]["source"] == "api"
