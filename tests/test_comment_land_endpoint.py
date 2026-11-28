"""ADR 0035: landing a comment into a target's `comments` array is posted
through POST /api/comment/land, not a direct state.json edit.
"""

import json

from interactive_docs.models import DocTarget
from interactive_docs.storage import _load_doc_state, _write_doc_state


def _post_comment(client, doc, section_id, text):
    response = client.post("/api/comment", json={"doc": doc, "section_id": section_id, "text": text})
    assert response.status_code == 200


def _comment_ids(data_dir, doc):
    comments_file = data_dir / doc / "comments.jsonl"
    return [json.loads(line)["id"] for line in comments_file.read_text(encoding="utf-8").splitlines()]


def test_land_appends_comment_and_bumps_version_by_one(client, doc, data_dir):
    _post_comment(client, doc, "general", "please review")
    comment_id = _comment_ids(data_dir, doc)[0]

    state = _load_doc_state(doc)
    start_version = state.version

    response = client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id}
    )
    assert response.status_code == 200
    assert response.json() == {"ok": True, "id": comment_id}

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    comments = reloaded.sections[0].comments
    assert len(comments) == 1
    assert comments[0].id == comment_id
    assert comments[0].text == "please review"


def test_land_does_not_modify_comments_jsonl(client, doc, data_dir):
    _post_comment(client, doc, "general", "please review")
    comments_file = data_dir / doc / "comments.jsonl"
    before = comments_file.read_bytes()
    comment_id = _comment_ids(data_dir, doc)[0]

    client.post("/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id})

    after = comments_file.read_bytes()
    assert after == before


def test_land_targets_nested_item(client, doc, data_dir):
    _post_comment(client, doc, "general", "nested please")
    comment_id = _comment_ids(data_dir, doc)[0]

    state = _load_doc_state(doc)
    state.sections[0].items = [DocTarget(id="nested-item", title="Nested")]
    _write_doc_state(doc, state)

    response = client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "nested-item", "comment_id": comment_id}
    )
    assert response.status_code == 200

    reloaded = _load_doc_state(doc)
    nested = reloaded.sections[0].items[0]
    assert len(nested.comments) == 1
    assert nested.comments[0].id == comment_id


def test_land_twice_is_idempotent_no_op(client, doc, data_dir):
    _post_comment(client, doc, "general", "please review")
    comment_id = _comment_ids(data_dir, doc)[0]

    first = client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id}
    )
    assert first.status_code == 200
    state_after_first = _load_doc_state(doc)
    version_after_first = state_after_first.version

    second = client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id}
    )
    assert second.status_code == 200
    assert second.json() == {"ok": True, "id": comment_id}

    reloaded = _load_doc_state(doc)
    assert reloaded.version == version_after_first
    assert len(reloaded.sections[0].comments) == 1


def test_land_unknown_comment_id_404s(client, doc):
    response = client.post(
        "/api/comment/land",
        json={"doc": doc, "section_id": "general", "comment_id": "does-not-exist"},
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown comment_id"}


def test_land_unknown_section_id_404s(client, doc, data_dir):
    _post_comment(client, doc, "general", "please review")
    comment_id = _comment_ids(data_dir, doc)[0]

    response = client.post(
        "/api/comment/land",
        json={"doc": doc, "section_id": "does-not-exist", "comment_id": comment_id},
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown section_id"}


def test_land_unknown_doc_404s(client):
    response = client.post(
        "/api/comment/land",
        json={"doc": "does-not-exist", "section_id": "general", "comment_id": "x"},
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_land_missing_fields_400s(client, doc):
    response = client.post("/api/comment/land", json={"doc": doc, "section_id": "general"})
    assert response.status_code == 400
    assert response.json() == {"error": "comment/land needs doc, section_id and comment_id"}
