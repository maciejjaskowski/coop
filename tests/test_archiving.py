"""ADR 0019: archiving is a marker file, never touches state.json/comments.jsonl."""


def test_archive_creates_marker_without_touching_state_or_comments(client, doc, data_dir):
    doc_dir = data_dir / doc
    state_before = (doc_dir / "state.json").read_bytes()

    response = client.post("/api/docs/archive", json={"doc": doc})
    assert response.status_code == 200
    assert (doc_dir / ".archived").exists()
    assert (doc_dir / "state.json").read_bytes() == state_before


def test_archived_doc_excluded_from_default_listing(client, doc):
    client.post("/api/docs/archive", json={"doc": doc})

    active = client.get("/api/docs").json()
    assert all(d["slug"] != doc for d in active)

    archived = client.get("/api/docs", params={"archived": "1"}).json()
    assert any(d["slug"] == doc for d in archived)


def test_unarchive_removes_marker(client, doc, data_dir):
    client.post("/api/docs/archive", json={"doc": doc})
    client.post("/api/docs/archive", json={"doc": doc, "archived": False})

    assert not (data_dir / doc / ".archived").exists()
