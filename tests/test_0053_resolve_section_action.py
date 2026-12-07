"""ADR 0053: the owner resolves a section with PUT /api/section/resolved."""

import pytest

from interactive_docs import storage

RESOLVE_URL = "/api/section/resolved"
AGENT_ID = "agent-1"


@pytest.fixture
def section_id(client, doc):
    return client.post("/api/section", json={"doc": doc, "title": "Topic"}).json()["id"]


def resolve(client, doc, section_id, resolved=True, **extra):
    return client.put(RESOLVE_URL, json={"doc": doc, "section_id": section_id, "resolved": resolved, **extra})


def stored_section(doc, section_id):
    return next(section for section in storage.load_doc_state(doc).sections if section.id == section_id)


def test_resolve_sets_flag_and_time_and_bumps_version_by_one(client, doc, section_id):
    version = storage.load_doc_state(doc).version

    response = resolve(client, doc, section_id)

    assert response.status_code == 200
    section = stored_section(doc, section_id)
    assert section.resolved is True
    assert section.resolved_ts
    assert storage.load_doc_state(doc).version == version + 1


def test_unresolve_clears_the_flag(client, doc, section_id):
    resolve(client, doc, section_id)

    response = resolve(client, doc, section_id, resolved=False)

    assert response.status_code == 200
    assert stored_section(doc, section_id).resolved is False


def test_flag_is_in_get_state_and_survives_reload(client, doc, section_id):
    resolve(client, doc, section_id)

    sections = client.get("/api/state", params={"doc": doc}).json()["sections"]

    assert next(section for section in sections if section["id"] == section_id)["resolved"] is True


def test_section_without_the_field_is_not_resolved(client, doc, section_id):
    assert not stored_section(doc, section_id).resolved


def test_unknown_section_is_404(client, doc):
    assert resolve(client, doc, "missing").status_code == 404


def test_unknown_doc_is_404(client, section_id):
    assert resolve(client, "no-such-doc", section_id).status_code == 404


def test_nested_item_is_not_a_resolvable_section(client, doc, section_id):
    item_id = client.post("/api/item", json={"doc": doc, "parent_id": section_id, "title": "Child"}).json()["id"]

    assert resolve(client, doc, item_id).status_code == 404


@pytest.mark.parametrize("reserved_id", sorted(storage.UNRESOLVABLE_SECTION_IDS))
def test_general_artifacts_and_shared_note_are_rejected_with_400(client, doc, reserved_id):
    assert resolve(client, doc, reserved_id).status_code == 400
    assert not stored_section(doc, reserved_id).resolved


def test_missing_resolved_value_is_400(client, doc, section_id):
    response = client.put(RESOLVE_URL, json={"doc": doc, "section_id": section_id})

    assert response.status_code == 400


def test_agent_request_is_refused(client, doc, section_id):
    response = resolve(client, doc, section_id, agent_id=AGENT_ID)

    assert response.status_code == 403
    assert not stored_section(doc, section_id).resolved


def test_agent_reply_in_resolved_section_reopens_it(client, doc, section_id, monkeypatch):
    resolve(client, doc, section_id)
    reopened_at = "2099-01-01T00:00:00+00:00"
    monkeypatch.setattr(storage, "now_iso", lambda: reopened_at)

    client.post("/api/reply", json={"doc": doc, "section_id": section_id, "text": "news"})

    section = stored_section(doc, section_id)
    assert section.resolved is False
    assert section.resolved_ts == reopened_at
    assert len(section.replies) == 1


def test_agent_reply_in_a_nested_item_reopens_the_top_level_section(client, doc, section_id):
    item_id = client.post("/api/item", json={"doc": doc, "parent_id": section_id, "title": "Child"}).json()["id"]
    resolve(client, doc, section_id)

    client.post("/api/reply", json={"doc": doc, "section_id": item_id, "text": "news"})

    assert stored_section(doc, section_id).resolved is False


def test_reopen_is_in_the_same_write_as_the_reply(client, doc, section_id):
    resolve(client, doc, section_id)
    version = storage.load_doc_state(doc).version

    client.post("/api/reply", json={"doc": doc, "section_id": section_id, "text": "news"})

    assert storage.load_doc_state(doc).version == version + 1


def test_status_only_reply_does_not_reopen(client, doc, section_id):
    resolve(client, doc, section_id)

    client.post("/api/reply", json={"doc": doc, "section_id": section_id, "implementation_status": "finished"})

    assert stored_section(doc, section_id).resolved is True


@pytest.mark.parametrize("default_id", [storage.GENERAL_SECTION_ID, storage.ARTIFACTS_SECTION_ID])
def test_agent_reply_in_general_or_artifacts_adds_reply_and_never_sets_resolved(client, doc, default_id):
    client.post("/api/reply", json={"doc": doc, "section_id": default_id, "text": "news"})

    section = stored_section(doc, default_id)
    assert len(section.replies) == 1
    assert not section.resolved
