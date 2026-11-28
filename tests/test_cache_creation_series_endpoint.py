"""GET /api/metrics/cache-creation-series?doc=<slug>&agent_id=<id> (ADR 0032
extended): per-minute cache-creation token usage for one agent card's own
agent_id, for the "statystyki" dashboard chart. Same best-effort philosophy
as GET /api/metrics -- no configured/reachable TokenUsageSource just means
an empty series, never a 500.
"""
from interactive_docs import storage
from interactive_docs.token_usage import TimeSeriesPoint


class _FakeSeriesSource:
    def __init__(self, points):
        self._points = points
        self.received_session_id = None

    def usage_for_session(self, session_id, start, end):
        return None

    def cache_creation_series(self, session_id, start, end, step_seconds=60):
        self.received_session_id = session_id
        return self._points


def test_cache_creation_series_404s_for_unknown_doc(client):
    response = client.get(
        "/api/metrics/cache-creation-series", params={"doc": "no-such-doc", "agent_id": "agent-a"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_cache_creation_series_400s_without_agent_id(client, doc):
    response = client.get("/api/metrics/cache-creation-series", params={"doc": doc})
    assert response.status_code == 400


def test_cache_creation_series_empty_when_no_source_configured(client, doc, monkeypatch):
    monkeypatch.setattr(storage, "_token_usage_source", lambda: None)
    response = client.get(
        "/api/metrics/cache-creation-series", params={"doc": doc, "agent_id": "agent-a"}
    )
    assert response.status_code == 200
    assert response.json() == {"agent_id": "agent-a", "points": []}


def test_cache_creation_series_returns_points_keyed_by_agent_id(client, doc, monkeypatch):
    fake = _FakeSeriesSource([TimeSeriesPoint(ts=1000.0, value=5.0), TimeSeriesPoint(ts=1060.0, value=7.5)])
    monkeypatch.setattr(storage, "_token_usage_source", lambda: fake)

    response = client.get(
        "/api/metrics/cache-creation-series", params={"doc": doc, "agent_id": "agent-a"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "agent_id": "agent-a",
        "points": [{"ts": 1000.0, "value": 5.0}, {"ts": 1060.0, "value": 7.5}],
    }
    assert fake.received_session_id == "agent-a"
