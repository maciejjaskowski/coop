"""GET /api/metrics?doc=<slug> (ADR 0027): reads every agent's own
<DATA_DIR>/_agents/<agent_id>/metrics.jsonl, filters to this doc, and
returns a per-agent + doc-wide summary for a UI widget -- no new counting
mechanism, just storage._metrics_summary reshaping scripts/collect_metrics.py's
own output.
"""
import json

from interactive_docs import storage


def _append_metrics_line(agent_id: str, line: dict) -> None:
    agent_dir = storage.DATA_DIR / "_agents" / agent_id
    agent_dir.mkdir(parents=True, exist_ok=True)
    with open(agent_dir / "metrics.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")


def test_metrics_404s_for_unknown_doc(client):
    response = client.get("/api/metrics", params={"doc": "no-such-doc"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_metrics_empty_for_doc_with_no_metrics_yet(client, doc):
    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    assert body["doc"] == doc
    assert body["agents"] == {}
    assert body["aggregate"] == {
        "metric_count": 0,
        "error_count": 0,
        "ack_latency_ms_avg": None,
        "final_latency_ms_avg": None,
        "total_tokens": 0,
    }


def test_metrics_summarizes_one_agents_records(client, doc):
    _append_metrics_line("agent-a", {
        "type": "metric", "doc": doc, "agent_id": "agent-a", "ts": "2026-01-01T00:00:00Z",
        "compressed_since_last": False, "ack_latency_ms": 1000, "final_latency_ms": 2000,
        "tokens": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 0,
                    "cache_creation_input_tokens": 0, "total_tokens": 15},
    })
    _append_metrics_line("agent-a", {
        "type": "metric", "doc": doc, "agent_id": "agent-a", "ts": "2026-01-01T00:05:00Z",
        "compressed_since_last": False, "ack_latency_ms": 2000, "final_latency_ms": 4000,
        "tokens": {"input_tokens": 20, "output_tokens": 10, "cache_read_input_tokens": 0,
                    "cache_creation_input_tokens": 0, "total_tokens": 30},
    })

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    agent = body["agents"]["agent-a"]
    assert agent["metric_count"] == 2
    assert agent["latest"]["ts"] == "2026-01-01T00:05:00Z"
    assert agent["ack_latency_ms"] == {"latest": 2000, "avg": 1500.0}
    assert agent["final_latency_ms"] == {"latest": 4000, "avg": 3000.0}
    assert agent["total_tokens"] == 45
    assert agent["errors"] == []

    assert body["aggregate"] == {
        "metric_count": 2,
        "error_count": 0,
        "ack_latency_ms_avg": 1500.0,
        "final_latency_ms_avg": 3000.0,
        "total_tokens": 45,
    }


def test_metrics_keeps_error_records_separate_from_metric_records(client, doc):
    _append_metrics_line("agent-a", {
        "type": "error", "source": "collect_metrics", "doc": doc,
        "reason": "TypeError(...)", "ts": "2026-01-01T00:00:00Z",
    })

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    agent = body["agents"]["agent-a"]
    assert agent["latest"] is None
    assert agent["metric_count"] == 0
    assert len(agent["errors"]) == 1
    assert agent["errors"][0]["reason"] == "TypeError(...)"
    assert body["aggregate"]["metric_count"] == 0
    assert body["aggregate"]["error_count"] == 1


def test_metrics_aggregates_across_multiple_agents(client, doc):
    _append_metrics_line("agent-a", {
        "type": "metric", "doc": doc, "agent_id": "agent-a", "ts": "2026-01-01T00:00:00Z",
        "ack_latency_ms": 1000, "final_latency_ms": 2000,
    })
    _append_metrics_line("agent-b", {
        "type": "metric", "doc": doc, "agent_id": "agent-b", "ts": "2026-01-01T00:00:00Z",
        "ack_latency_ms": 3000, "final_latency_ms": 6000,
    })

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    assert set(body["agents"]) == {"agent-a", "agent-b"}
    assert body["aggregate"]["metric_count"] == 2
    assert body["aggregate"]["ack_latency_ms_avg"] == 2000.0
    assert body["aggregate"]["final_latency_ms_avg"] == 4000.0


def test_metrics_ignores_records_for_other_docs(client, doc):
    _append_metrics_line("agent-a", {
        "type": "metric", "doc": "some-other-doc", "agent_id": "agent-a",
        "ts": "2026-01-01T00:00:00Z", "ack_latency_ms": 1000, "final_latency_ms": 2000,
    })

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    assert response.json()["agents"] == {}


def test_metrics_ignores_collector_cursor_dir(client, doc):
    # _agents/_collector/<slug>.json is the version cursor, not an agent --
    # must never be scanned as if it were one.
    cursor_dir = storage.DATA_DIR / "_agents" / "_collector"
    cursor_dir.mkdir(parents=True, exist_ok=True)
    (cursor_dir / f"{doc}.json").write_text(json.dumps({"version": 1}), encoding="utf-8")

    response = client.get("/api/metrics", params={"doc": doc})
    assert response.status_code == 200
    assert response.json()["agents"] == {}
