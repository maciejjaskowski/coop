"""GET /api/state exposes the same `tag_counts`/`work_status_counts` summary
GET /api/docs already attaches to each doc card on the hub home page --
reusing storage._tag_counts/_work_status_counts as-is, so a single doc's own
page can render the identical counts.
"""

from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_state_reports_zero_counts_for_doc_with_no_tags_or_statuses(client, doc):
    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    assert body["tag_counts"] == {"done": 0, "in-progress": 0, "waiting-for-reply": 0}
    assert body["work_status_counts"] == {
        "not_started": 0,
        "queued": 0,
        "in_progress": 0,
        "finished": 0,
    }


def test_state_reports_counts_matching_tagged_sections(client, doc):
    state = _load_doc_state(doc)
    state.sections[0].tags = ["done"]
    state.sections[0].implementation_status = "finished"
    state.sections[1].tags = ["in-progress"]
    state.sections[1].implementation_status = "in_progress"
    _write_doc_state(doc, state)

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200
    body = response.json()
    assert body["tag_counts"] == {"done": 1, "in-progress": 1, "waiting-for-reply": 0}
    assert body["work_status_counts"] == {
        "not_started": 0,
        "queued": 0,
        "in_progress": 1,
        "finished": 1,
    }


def test_state_counts_match_api_docs_counts_for_same_doc(client, doc):
    state = _load_doc_state(doc)
    state.sections[0].tags = ["waiting-for-reply"]
    _write_doc_state(doc, state)

    state_counts = client.get("/api/state", params={"doc": doc}).json()["tag_counts"]
    docs_listing = client.get("/api/docs").json()
    docs_counts = next(d for d in docs_listing if d["slug"] == doc)["tag_counts"]
    assert state_counts == docs_counts
