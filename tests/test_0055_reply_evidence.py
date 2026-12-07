"""ADR 0055 (amends 0028, follows 0047): a reply may carry an optional
evidence list. ADR 0048 / 0050: the data behind the change marker
(html_ts plus the snapshot in history) comes from the section rewrite.
"""

import json

import pytest

from interactive_docs.storage import load_doc_state, state_file

SECTION_ID = "general"
EVIDENCE_URL = "https://example.com/source"
EVIDENCE_SECTION = "decisions"
EVIDENCE_QUOTE = "the value is 42"
REPLY_TEXT = "It is 42."
EVIDENCE_ITEMS = [
    {"url": EVIDENCE_URL, "quote": EVIDENCE_QUOTE},
    {"section_id": EVIDENCE_SECTION},
]
VERSION_STEP = 1
STATUS = "in_progress"
THINKING_KIND = "thinking"


def post_reply(client, doc, **extra):
    return client.post(
        "/api/reply", json={"doc": doc, "section_id": SECTION_ID, "text": REPLY_TEXT, **extra}
    )


def stored_replies(doc):
    return json.loads(state_file(doc).read_text())["sections"][0]["replies"]


def test_reply_with_evidence_stores_it_and_bumps_version_by_one(client, doc):
    start = load_doc_state(doc).version

    response = post_reply(client, doc, evidence=EVIDENCE_ITEMS)

    assert response.status_code == 200
    state = load_doc_state(doc)
    assert state.version == start + VERSION_STEP
    evidence = state.sections[0].replies[0].evidence
    assert [item.url for item in evidence] == [EVIDENCE_URL, None]
    assert evidence[0].quote == EVIDENCE_QUOTE
    assert evidence[1].section_id == EVIDENCE_SECTION


def test_reply_without_evidence_stores_no_evidence_key(client, doc):
    post_reply(client, doc)

    assert "evidence" not in stored_replies(doc)[0]


@pytest.mark.parametrize("empty", [None, []])
def test_reply_with_empty_evidence_stores_no_evidence_key(client, doc, empty):
    post_reply(client, doc, evidence=empty)

    assert "evidence" not in stored_replies(doc)[0]


@pytest.mark.parametrize("bad_item", [{}, {"quote": EVIDENCE_QUOTE}, {"url": ""}])
def test_evidence_item_without_source_is_rejected(client, doc, bad_item):
    start = load_doc_state(doc).version

    response = post_reply(client, doc, evidence=[bad_item])

    assert response.status_code == 400
    assert load_doc_state(doc).version == start


def test_old_reply_without_the_field_still_loads(client, doc):
    path = state_file(doc)
    raw = json.loads(path.read_text())
    raw["sections"][0]["replies"] = [{"id": "old", "text": "legacy", "ts": "2026-01-01T00:00:00+00:00"}]
    path.write_text(json.dumps(raw))

    reply = load_doc_state(doc).sections[0].replies[0]

    assert reply.text == "legacy"
    assert reply.evidence is None


def test_corrupt_stored_evidence_item_is_dropped_not_the_reply(client, doc):
    path = state_file(doc)
    raw = json.loads(path.read_text())
    raw["sections"][0]["replies"] = [
        {"id": "r1", "text": REPLY_TEXT, "evidence": [{"quote": "no source"}, {"url": EVIDENCE_URL}, "junk"]}
    ]
    path.write_text(json.dumps(raw))

    reply = load_doc_state(doc).sections[0].replies[0]

    assert [item.url for item in reply.evidence] == [EVIDENCE_URL]


def test_state_endpoint_returns_evidence_to_the_browser(client, doc):
    post_reply(client, doc, evidence=EVIDENCE_ITEMS)

    replies = client.get("/api/state", params={"doc": doc}).json()["sections"][0]["replies"]

    assert replies[0]["evidence"][0]["url"] == EVIDENCE_URL


def test_rewrite_gives_the_change_marker_data_with_exact_version_delta(client, doc):
    start = load_doc_state(doc).version
    client.put("/api/section/html", json={"doc": doc, "section_id": SECTION_ID, "html": "<p>first</p>"})
    client.put("/api/section/html", json={"doc": doc, "section_id": SECTION_ID, "html": "<p>second</p>"})

    section = client.get("/api/state", params={"doc": doc}).json()["sections"][0]

    assert load_doc_state(doc).version == start + 2 * VERSION_STEP
    assert section["html"] == "<p>second</p>"
    assert section["history"][-1]["html"] == "<p>first</p>"
    assert section["html_ts"]


def test_instructions_ask_the_agent_for_evidence(client):
    text = client.get("/api/instructions").text

    assert "evidence" in text
    assert "section_id" in text


def test_status_only_call_ignores_evidence_and_adds_no_reply(client, doc):
    start = len(stored_replies(doc))

    response = client.post(
        "/api/reply",
        json={"doc": doc, "section_id": SECTION_ID, "implementation_status": STATUS, "evidence": EVIDENCE_ITEMS},
    )

    assert response.status_code == 200
    assert len(stored_replies(doc)) == start


def test_thinking_reply_keeps_its_evidence(client, doc):
    response = post_reply(client, doc, kind=THINKING_KIND, evidence=EVIDENCE_ITEMS)

    assert response.status_code == 200
    stored = stored_replies(doc)[-1]
    assert stored["kind"] == THINKING_KIND
    assert [item.get("url") for item in stored["evidence"]] == [EVIDENCE_URL, None]
