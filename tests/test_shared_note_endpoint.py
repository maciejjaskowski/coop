"""ADR 0036: a doc's `shared_note` is edited via PUT /api/shared-note --
the structural inverse of notes.json (ADR 0034): the agent must always read
it, but is never notified of an edit (no comments.jsonl line is written).
"""

import json

from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_put_shared_note_sets_text_and_bumps_version_by_one(client, doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    response = client.put("/api/shared-note", json={"doc": doc, "text": "Remember: stay terse."})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    assert reloaded.shared_note.text == "Remember: stay terse."
    assert reloaded.shared_note.updated_ts is not None


def test_put_shared_note_never_writes_comments_jsonl(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"
    before = comments_file.read_bytes() if comments_file.exists() else b""

    client.put("/api/shared-note", json={"doc": doc, "text": "a reminder"})

    after = comments_file.read_bytes() if comments_file.exists() else b""
    assert after == before


def test_put_shared_note_empty_text_clears_it(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "something"})
    response = client.put("/api/shared-note", json={"doc": doc, "text": ""})
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.shared_note.text == ""


def test_put_shared_note_overwrites_previous_text(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "first"})
    client.put("/api/shared-note", json={"doc": doc, "text": "second"})

    reloaded = _load_doc_state(doc)
    assert reloaded.shared_note.text == "second"


def test_put_shared_note_missing_doc_400s(client):
    response = client.put("/api/shared-note", json={"text": "x"})
    assert response.status_code == 400
    assert response.json() == {"error": "shared-note needs doc"}


def test_put_shared_note_unknown_doc_404s(client):
    response = client.put("/api/shared-note", json={"doc": "does-not-exist", "text": "x"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_doc_without_shared_note_defaults_to_none(client, doc):
    state = _load_doc_state(doc)
    assert state.shared_note is None


def test_shared_note_rides_along_in_get_api_state(client, doc):
    client.put("/api/shared-note", json={"doc": doc, "text": "hello"})

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    assert response.json()["shared_note"]["text"] == "hello"


def test_doc_without_shared_note_omits_it_from_get_api_state(client, doc):
    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    assert "shared_note" not in response.json()


def test_ensure_shared_note_section_creates_it_for_a_doc_missing_it(client, doc, data_dir):
    # Every doc created via POST /api/docs already has this section by
    # default (ADR 0036 extension) -- to exercise the backfill path, this
    # test removes it first, as if `doc` predated that default.
    state = _load_doc_state(doc)
    state.sections = [s for s in state.sections if s.id != "notatka-wspolna"]
    _write_doc_state(doc, state)
    start_version = state.version

    response = client.post("/api/shared-note/section", json={"doc": doc})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    section = next(s for s in reloaded.sections if s.id == "notatka-wspolna")
    assert section.title == "Notatka wspólna"
    assert section.html == ""


def test_ensure_shared_note_section_is_idempotent_no_op(client, doc, data_dir):
    first = client.post("/api/shared-note/section", json={"doc": doc})
    assert first.status_code == 200
    state_after_first = _load_doc_state(doc)
    version_after_first = state_after_first.version
    sections_after_first = len(state_after_first.sections)

    second = client.post("/api/shared-note/section", json={"doc": doc})
    assert second.status_code == 200
    assert second.json() == {"ok": True}

    reloaded = _load_doc_state(doc)
    assert reloaded.version == version_after_first
    assert len(reloaded.sections) == sections_after_first


def test_ensure_shared_note_section_missing_doc_400s(client):
    response = client.post("/api/shared-note/section", json={})
    assert response.status_code == 400
    assert response.json() == {"error": "shared-note/section needs doc"}


def test_ensure_shared_note_section_unknown_doc_404s(client):
    response = client.post("/api/shared-note/section", json={"doc": "does-not-exist"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_new_doc_gets_shared_note_section_by_default(client, data_dir):
    slug = client.post("/api/docs", json={"title": "Fresh Doc"}).json()["slug"]

    state = _load_doc_state(slug)
    section = next((s for s in state.sections if s.id == "notatka-wspolna"), None)
    assert section is not None
    assert section.title == "Notatka wspólna"
    assert section.html == ""


# ADR 0041: POST /api/shared-note/propose writes a sidecar file (never
# state.json) that GET /api/state surfaces as `pending_shared_note_proposal`;
# PUT /api/shared-note deletes that sidecar on every successful save.


def test_propose_shared_note_creates_sidecar_file(client, doc, data_dir):
    response = client.post("/api/shared-note/propose", json={"doc": doc, "text": "proposed text"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    sidecar = data_dir / doc / "shared_note_proposal.json"
    assert sidecar.exists()
    saved = json.loads(sidecar.read_text(encoding="utf-8"))
    assert saved["text"] == "proposed text"
    assert saved["proposed_ts"]


def test_propose_shared_note_does_not_touch_state_json(client, doc, data_dir):
    before = _load_doc_state(doc)

    client.post("/api/shared-note/propose", json={"doc": doc, "text": "proposed text"})

    after = _load_doc_state(doc)
    assert after.version == before.version
    assert after.shared_note is None


def test_propose_shared_note_never_writes_comments_jsonl(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"
    before = comments_file.read_bytes() if comments_file.exists() else b""

    client.post("/api/shared-note/propose", json={"doc": doc, "text": "proposed text"})

    after = comments_file.read_bytes() if comments_file.exists() else b""
    assert after == before


def test_second_propose_overwrites_the_first(client, doc, data_dir):
    client.post("/api/shared-note/propose", json={"doc": doc, "text": "first proposal"})
    client.post("/api/shared-note/propose", json={"doc": doc, "text": "second proposal"})

    sidecar = data_dir / doc / "shared_note_proposal.json"
    saved = json.loads(sidecar.read_text(encoding="utf-8"))
    assert saved["text"] == "second proposal"


def test_propose_shared_note_missing_doc_400s(client):
    response = client.post("/api/shared-note/propose", json={"text": "x"})
    assert response.status_code == 400
    assert response.json() == {"error": "shared-note/propose needs doc"}


def test_propose_shared_note_unknown_doc_404s(client):
    response = client.post("/api/shared-note/propose", json={"doc": "does-not-exist", "text": "x"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_get_api_state_surfaces_pending_proposal_when_sidecar_exists(client, doc):
    client.post("/api/shared-note/propose", json={"doc": doc, "text": "proposed text"})

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    proposal = response.json()["pending_shared_note_proposal"]
    assert proposal["text"] == "proposed text"
    assert proposal["proposed_ts"]


def test_get_api_state_omits_pending_proposal_when_no_sidecar(client, doc):
    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    assert "pending_shared_note_proposal" not in response.json()


def test_put_shared_note_deletes_pending_proposal_sidecar(client, doc, data_dir):
    client.post("/api/shared-note/propose", json={"doc": doc, "text": "proposed text"})
    sidecar = data_dir / doc / "shared_note_proposal.json"
    assert sidecar.exists()

    response = client.put("/api/shared-note", json={"doc": doc, "text": "final text"})
    assert response.status_code == 200

    assert not sidecar.exists()
    response = client.get("/api/state", params={"doc": doc})
    assert "pending_shared_note_proposal" not in response.json()


def test_put_shared_note_works_fine_with_no_pending_proposal(client, doc, data_dir):
    sidecar = data_dir / doc / "shared_note_proposal.json"
    assert not sidecar.exists()

    response = client.put("/api/shared-note", json={"doc": doc, "text": "final text"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert not sidecar.exists()
