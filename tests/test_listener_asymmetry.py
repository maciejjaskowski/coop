"""ADR 0011: listener registration is add-only by Claude Code (/api/listen),
clear-only by the browser (/api/listeners/clear) -- never the reverse.
"""


def test_listen_is_add_only_and_idempotent(client, doc):
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})

    listeners = client.get("/api/docs").json()
    entry = next(d for d in listeners if d["slug"] == doc)
    assert [l["agent_id"] for l in entry["listeners"]] == ["agent-1"]


def test_clear_one_listener_appends_stop_listening_control_line(client, doc, data_dir):
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-2"})

    response = client.post("/api/listeners/clear", json={"doc": doc, "agent_id": "agent-1"})
    assert response.status_code == 200

    listeners = client.get("/api/docs").json()
    entry = next(d for d in listeners if d["slug"] == doc)
    assert [l["agent_id"] for l in entry["listeners"]] == ["agent-2"]

    import json

    comments_file = data_dir / doc / "comments.jsonl"
    control_lines = [json.loads(line) for line in comments_file.read_text(encoding="utf-8").splitlines()]
    assert len(control_lines) == 1
    assert control_lines[0]["type"] == "stop_listening"
    assert control_lines[0]["doc"] == doc
    assert control_lines[0]["agent_id"] == "agent-1"


def test_clear_without_agent_id_removes_all_listeners(client, doc):
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-2"})

    client.post("/api/listeners/clear", json={"doc": doc})

    listeners = client.get("/api/docs").json()
    entry = next(d for d in listeners if d["slug"] == doc)
    assert entry["listeners"] == []
