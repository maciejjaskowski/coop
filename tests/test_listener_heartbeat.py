"""ADR 0011 amended by ADR 0049: agents send heartbeats, the server reports a
listener as silent after a timeout, and never removes a listener by timeout.
"""

from datetime import datetime, timedelta, timezone

import pytest

from interactive_docs import storage

START = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
TIMEOUT_SECONDS = 120


class FakeClock:
    def __init__(self):
        self.current = START

    def advance(self, seconds):
        self.current += timedelta(seconds=seconds)

    def __call__(self):
        return self.current


@pytest.fixture
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr(storage, "utc_now", fake)
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", TIMEOUT_SECONDS)
    return fake


def _listeners(client, doc):
    return client.get("/api/state", params={"doc": doc}).json()["listeners"]


def _state(client, doc):
    return client.get("/api/state", params={"doc": doc}).json()


def test_listen_sets_last_seen(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    listener = _listeners(client, doc)[0]
    assert listener["last_seen"] == START.isoformat(timespec="seconds")
    assert listener["registered_at"] == START.isoformat(timespec="seconds")
    assert listener["silent"] is False
    assert listener["silent_seconds"] is None


def test_listen_again_refreshes_last_seen_and_keeps_registered_at(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(30)
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    listeners = _listeners(client, doc)
    assert len(listeners) == 1
    assert listeners[0]["registered_at"] == START.isoformat(timespec="seconds")
    assert listeners[0]["last_seen"] == (START + timedelta(seconds=30)).isoformat(timespec="seconds")


def test_heartbeat_updates_last_seen(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(60)
    response = client.post("/api/heartbeat", json={"doc": doc, "agent_id": "a1"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert _listeners(client, doc)[0]["last_seen"] == (START + timedelta(seconds=60)).isoformat(
        timespec="seconds"
    )


def test_listener_is_silent_after_timeout(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(TIMEOUT_SECONDS + 5)
    listener = _listeners(client, doc)[0]
    assert listener["silent"] is True
    assert listener["silent_seconds"] == TIMEOUT_SECONDS + 5


def test_listener_is_live_exactly_at_timeout(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(TIMEOUT_SECONDS)
    assert _listeners(client, doc)[0]["silent"] is False


def test_silent_listener_is_never_removed(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(TIMEOUT_SECONDS * 1000)
    assert [entry["agent_id"] for entry in _listeners(client, doc)] == ["a1"]


def test_heartbeat_brings_silent_listener_back_live(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(TIMEOUT_SECONDS + 50)
    assert _listeners(client, doc)[0]["silent"] is True
    client.post("/api/heartbeat", json={"doc": doc, "agent_id": "a1"})
    listener = _listeners(client, doc)[0]
    assert listener["silent"] is False
    assert listener["silent_seconds"] is None


def test_heartbeat_for_unknown_listener_is_404_and_does_not_register(client, doc, clock):
    response = client.post("/api/heartbeat", json={"doc": doc, "agent_id": "ghost"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown listener"}
    assert _listeners(client, doc) == []


def test_heartbeat_does_not_re_add_a_listener_cleared_by_the_human(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    client.post("/api/listeners/clear", json={"doc": doc, "agent_id": "a1"})
    response = client.post("/api/heartbeat", json={"doc": doc, "agent_id": "a1"})
    assert response.status_code == 404
    assert _listeners(client, doc) == []


@pytest.mark.parametrize("body", [{"agent_id": "a1"}, {"doc": "x"}, {}])
def test_heartbeat_without_doc_or_agent_id_is_400(client, clock, body):
    assert client.post("/api/heartbeat", json=body).status_code == 400


def test_listener_without_any_timestamp_is_silent_with_unknown_duration(client, doc, data_dir, clock):
    (data_dir / doc / "listeners.json").write_text('[{"agent_id": "old"}]', encoding="utf-8")
    listener = _listeners(client, doc)[0]
    assert listener["silent"] is True
    assert listener["silent_seconds"] is None


def test_silence_falls_back_to_registered_at_without_last_seen(client, doc, data_dir, clock):
    registered_at = (START - timedelta(seconds=500)).isoformat(timespec="seconds")
    (data_dir / doc / "listeners.json").write_text(
        f'[{{"agent_id": "old", "registered_at": "{registered_at}"}}]', encoding="utf-8"
    )
    listener = _listeners(client, doc)[0]
    assert listener["silent"] is True
    assert listener["silent_seconds"] == 500


def test_agent_silent_seconds_is_null_without_listeners(client, doc, clock):
    assert _state(client, doc)["agent_silent_seconds"] is None


def test_agent_silent_seconds_is_null_while_any_listener_is_live(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(TIMEOUT_SECONDS + 10)
    client.post("/api/listen", json={"doc": doc, "agent_id": "a2"})
    assert _state(client, doc)["agent_silent_seconds"] is None


def test_agent_silent_seconds_is_minimum_when_all_listeners_are_silent(client, doc, clock):
    client.post("/api/listen", json={"doc": doc, "agent_id": "a1"})
    clock.advance(40)
    client.post("/api/listen", json={"doc": doc, "agent_id": "a2"})
    clock.advance(TIMEOUT_SECONDS + 10)
    expected = TIMEOUT_SECONDS + 10
    assert _state(client, doc)["agent_silent_seconds"] == expected
    listing = next(d for d in client.get("/api/docs").json() if d["slug"] == doc)
    assert listing["agent_silent_seconds"] == expected
    assert listing["listeners"] == _listeners(client, doc)
