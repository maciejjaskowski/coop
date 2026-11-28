"""ADR 0018: viewing a doc (GET /api/state) IS marking it read -- no separate
endpoint. Every reply id present at call time is recorded; ids that were
still unread just before the call come back once as _unread_reply_ids.
"""

from interactive_docs.models import ReplyEntry
from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_first_poll_reports_unread_reply_and_marks_it_read(client, doc):
    state = _load_doc_state(doc)
    reply = ReplyEntry(id="reply-1", text="Looks good.")
    state.sections[0].replies.append(reply)
    _write_doc_state(doc, state)

    first_poll = client.get("/api/state", params={"doc": doc}).json()
    assert first_poll["_unread_reply_ids"] == ["reply-1"]

    second_poll = client.get("/api/state", params={"doc": doc}).json()
    assert second_poll["_unread_reply_ids"] == []


def test_unread_reply_marks_doc_has_unread_in_listing(client, doc):
    state = _load_doc_state(doc)
    state.sections[0].replies.append(ReplyEntry(id="reply-1", text="Looks good."))
    _write_doc_state(doc, state)

    listing = client.get("/api/docs").json()
    assert next(d for d in listing if d["slug"] == doc)["has_unread"] is True

    client.get("/api/state", params={"doc": doc})

    listing = client.get("/api/docs").json()
    assert next(d for d in listing if d["slug"] == doc)["has_unread"] is False
