"""ADR 0048 (with ADR 0009): PUT /api/section/html rewrites a section's html,
snapshots the previous html into `history`, and bumps `version` by exactly 1.
"""

import json
from datetime import datetime, timezone

from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state



START_HTML = "<p>Start writing — a comment here kicks off the conversation.</p>"


def land_comment(doc):
    state = load_doc_state(doc)
    state.sections[0].comments.append(
        CommentEntry(id="c1", text="hi", ts=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    )
    write_doc_state(doc, state)


def rewrite(client, doc, section_id, html):
    return client.put("/api/section/html", json={"doc": doc, "section_id": section_id, "html": html})


def test_rewrite_sets_html_snapshots_previous_and_bumps_version_by_one(client, doc, data_dir):
    before = load_doc_state(doc)
    previous_html = before.sections[0].html

    response = rewrite(client, doc, "general", "<p>new</p>")

    assert response.status_code == 200
    assert response.json() == {"ok": True}
    after = load_doc_state(doc)
    assert after.version == before.version + 1
    assert after.sections[0].html == "<p>new</p>"
    assert [entry.html for entry in after.sections[0].history] == [previous_html]
    assert after.sections[0].history[0].ts


def test_history_only_grows_across_rewrites(client, doc, data_dir):
    rewrite(client, doc, "general", "<p>one</p>")
    rewrite(client, doc, "general", "<p>two</p>")

    history = load_doc_state(doc).sections[0].history
    assert [entry.html for entry in history] == [START_HTML, "<p>one</p>"]


def test_same_html_is_a_noop(client, doc, data_dir):
    rewrite(client, doc, "general", "<p>one</p>")
    version = load_doc_state(doc).version

    rewrite(client, doc, "general", "<p>one</p>")

    after = load_doc_state(doc)
    assert after.version == version
    assert len(after.sections[0].history) == 1


def test_empty_previous_html_is_not_snapshotted(client, doc, data_dir):
    created = client.post("/api/section", json={"doc": doc, "title": "Decisions"}).json()["id"]

    rewrite(client, doc, created, "<ul></ul>")

    target = load_doc_state(doc).sections[-1]
    assert target.html == "<ul></ul>"
    assert not target.history


def test_rewrite_targets_nested_item(client, doc, data_dir):
    item_id = client.post(
        "/api/item", json={"doc": doc, "parent_id": "general", "title": "Nested", "html": "<p>a</p>"}
    ).json()["id"]

    rewrite(client, doc, item_id, "<p>b</p>")

    item = load_doc_state(doc).sections[0].items[0]
    assert item.html == "<p>b</p>"
    assert [entry.html for entry in item.history] == ["<p>a</p>"]


def test_rewrite_rejects_bad_requests(client, doc, data_dir):
    assert client.put("/api/section/html", json={"doc": doc, "section_id": "general"}).status_code == 400
    assert client.put("/api/section/html", json={"doc": doc, "html": "x"}).status_code == 400
    assert rewrite(client, "no-such-doc", "general", "x").status_code == 404
    unknown = rewrite(client, doc, "no-such-section", "x")
    assert unknown.status_code == 404
    assert unknown.json() == {"error": "unknown section_id"}


def test_empty_string_is_a_valid_replacement_and_snapshots_previous(client, doc, data_dir):
    response = rewrite(client, doc, "general", "")

    assert response.status_code == 200
    target = load_doc_state(doc).sections[0]
    assert target.html == ""
    assert [entry.html for entry in target.history] == [START_HTML]


def test_shared_note_section_is_not_rewritable(client, doc, data_dir):
    version = load_doc_state(doc).version

    response = rewrite(client, doc, "notatka-wspolna", "<p>x</p>")

    assert response.status_code == 400
    assert load_doc_state(doc).version == version


def test_rewrite_records_a_metric_line_when_agent_id_given(client, doc, data_dir):
    land_comment(doc)

    client.put(
        "/api/section/html",
        json={"doc": doc, "section_id": "general", "html": "<p>x</p>", "agent_id": "agent-a"},
    )

    lines = (data_dir / "_agents" / "agent-a" / "metrics.jsonl").read_text().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["source"] == "api"
