"""ADR 0033: `awaiting_user_input` is set by an agent directly in
state.json (same as `implementation_status`), but cleared from the
browser via POST /api/awaiting/clear, not a queued request.
"""

from interactive_docs.models import AwaitingUserInput, DocTarget
from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_clear_sets_field_to_none_and_bumps_version(client, doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].awaiting_user_input = AwaitingUserInput(active=True, note="pick an option")
    start_version = state.version
    _write_doc_state(doc, state)

    response = client.post("/api/awaiting/clear", json={"doc": doc, "section_id": "general"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].awaiting_user_input is None
    assert reloaded.version == start_version + 1


def test_clear_targets_nested_item(client, doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].items = [
        DocTarget(id="nested-item", title="Nested", awaiting_user_input=AwaitingUserInput(active=True))
    ]
    _write_doc_state(doc, state)

    response = client.post("/api/awaiting/clear", json={"doc": doc, "section_id": "nested-item"})
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].items[0].awaiting_user_input is None


def test_clear_is_a_noop_when_nothing_was_awaiting(client, doc, data_dir):
    response = client.post("/api/awaiting/clear", json={"doc": doc, "section_id": "general"})
    assert response.status_code == 200
    assert _load_doc_state(doc).sections[0].awaiting_user_input is None


def test_clear_unknown_doc_returns_404(client, data_dir):
    response = client.post(
        "/api/awaiting/clear", json={"doc": "no-such-doc", "section_id": "general"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_clear_unknown_section_id_returns_404(client, doc, data_dir):
    response = client.post(
        "/api/awaiting/clear", json={"doc": doc, "section_id": "no-such-section"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown section_id"}


def test_clear_missing_section_id_returns_400(client, doc, data_dir):
    response = client.post("/api/awaiting/clear", json={"doc": doc})
    assert response.status_code == 400
    assert response.json() == {"error": "awaiting/clear needs doc and section_id"}


def test_awaiting_user_input_round_trips_through_state_json(doc, data_dir):
    state = _load_doc_state(doc)
    state.sections[0].awaiting_user_input = AwaitingUserInput(active=True, note="need a decision")
    _write_doc_state(doc, state)

    reloaded = _load_doc_state(doc)
    assert reloaded.sections[0].awaiting_user_input == AwaitingUserInput(
        active=True, note="need a decision"
    )
