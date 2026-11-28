"""GET /api/state exposes the same `listeners` list GET /api/docs already
attaches to each doc card on the hub home page -- reusing
storage._read_listeners as-is, so a single doc's own page (doc.html) can show
who is currently listening on this specific document without a new endpoint.
"""


def test_state_reports_empty_listeners_for_doc_with_no_listeners(client, doc):
    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    assert response.json()["listeners"] == []


def test_state_reports_registered_listener(client, doc):
    listen_response = client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})
    assert listen_response.status_code == 200

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    listeners = response.json()["listeners"]
    assert len(listeners) == 1
    assert listeners[0]["agent_id"] == "agent-1"


def test_state_listeners_match_api_docs_listeners_for_same_doc(client, doc):
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-2"})

    state_listeners = client.get("/api/state", params={"doc": doc}).json()["listeners"]
    docs_listing = client.get("/api/docs").json()
    docs_listeners = next(d for d in docs_listing if d["slug"] == doc)["listeners"]
    assert state_listeners == docs_listeners


def test_state_404_for_unknown_doc_unaffected_by_listeners_field(client):
    response = client.get("/api/state", params={"doc": "no-such-doc"})
    assert response.status_code == 404
