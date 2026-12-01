"""ADR 0028: the agent's own reply is posted through POST /api/reply,
not a direct state.json edit.
"""

from interactive_docs.models import AwaitingUserInput, DocTarget
from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_reply_lands_in_target_and_bumps_version_by_one(client, doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    response = client.post(
        "/api/reply", json={"doc": doc, "section_id": "general", "text": "Looks good."}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert "id" in body

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    replies = reloaded.sections[0].replies
    assert len(replies) == 1
    assert replies[0].text == "Looks good."
    assert replies[0].id == body["id"]


def test_reply_targets_nested_item(client, doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].items = [DocTarget(id="nested-item", title="Nested")]
    _write_doc_state(doc, state)

    response = client.post(
        "/api/reply", json={"doc": doc, "section_id": "nested-item", "text": "Nested reply"}
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    nested = reloaded.sections[0].items[0]
    assert len(nested.replies) == 1
    assert nested.replies[0].text == "Nested reply"


def test_reply_unknown_doc_returns_404(client, data_dir):
    response = client.post(
        "/api/reply", json={"doc": "no-such-doc", "section_id": "general", "text": "hi"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_reply_unknown_section_id_returns_404(client, doc, data_dir):
    response = client.post(
        "/api/reply", json={"doc": doc, "section_id": "no-such-section", "text": "hi"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown section_id"}


def test_reply_missing_field_returns_400(client, doc, data_dir):
    response = client.post("/api/reply", json={"doc": doc, "section_id": "general"})
    assert response.status_code == 400


# ADR 0028 Extension: implementation_status/awaiting_user_input in the same call.


def test_reply_without_status_keys_leaves_existing_status_fields_untouched(client, doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].implementation_status = "researching"
    state.sections[0].awaiting_user_input = AwaitingUserInput(active=True, note="pick an option")
    _write_doc_state(doc, state)

    response = client.post(
        "/api/reply", json={"doc": doc, "section_id": "general", "text": "Old-style call."}
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].implementation_status == "researching"
    assert reloaded.sections[0].awaiting_user_input.active is True
    assert reloaded.sections[0].awaiting_user_input.note == "pick an option"


def test_reply_with_implementation_status_sets_it(client, doc, data_dir):
    response = client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Working on it.",
            "implementation_status": "implementing",
        },
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].implementation_status == "implementing"


def test_reply_with_awaiting_user_input_null_clears_it(client, doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].awaiting_user_input = AwaitingUserInput(active=True, note="need a decision")
    _write_doc_state(doc, state)

    response = client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Resolved, thanks.",
            "awaiting_user_input": None,
        },
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].awaiting_user_input is None


def test_reply_with_awaiting_user_input_sets_it(client, doc, data_dir):
    response = client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Need your call here.",
            "awaiting_user_input": {"active": True, "note": "pick A or B"},
        },
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].awaiting_user_input.active is True
    assert reloaded.sections[0].awaiting_user_input.note == "pick A or B"


def test_reply_and_status_update_land_in_single_version_bump(client, doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    response = client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Done.",
            "implementation_status": "finished",
            "awaiting_user_input": None,
        },
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    assert len(reloaded.sections[0].replies) == 1
    assert reloaded.sections[0].implementation_status == "finished"
    assert reloaded.sections[0].awaiting_user_input is None


def test_reply_with_empty_text_but_status_field_is_a_status_only_call(client, doc, data_dir):
    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "", "implementation_status": "blocked"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["id"] is None

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].implementation_status == "blocked"
    assert reloaded.sections[0].replies == []


# ADR 0047: the `kind` field, round-tripping through POST /api/reply.


def test_reply_with_kind_thinking_is_stored_on_the_reply_entry(client, doc, data_dir):
    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": "general", "text": "pondering...", "kind": "thinking"},
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    replies = reloaded.sections[0].replies
    assert len(replies) == 1
    assert replies[0].text == "pondering..."
    assert replies[0].kind == "thinking"


def test_reply_without_kind_leaves_it_none(client, doc, data_dir):
    response = client.post(
        "/api/reply", json={"doc": doc, "section_id": "general", "text": "Looks good."}
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].replies[0].kind is None


def test_reply_with_no_text_and_no_status_keys_returns_400(client, doc, data_dir):
    response = client.post("/api/reply", json={"doc": doc, "section_id": "general", "text": ""})
    assert response.status_code == 400
    assert response.json() == {
        "error": "reply needs text, implementation_status, or awaiting_user_input"
    }
