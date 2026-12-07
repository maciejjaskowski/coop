"""ADR 0044: the tag_request id is the daemon cursor `since_id` and lands in
comments.jsonl, so the hub refuses a client id outside the fixed format and
stores nothing for it.
"""

import pytest

from interactive_docs import storage


def _post(client, doc, tag_id):
    return client.post(
        "/api/tags",
        json={"doc": doc, "section_id": "general", "tags": ["done"], "id": tag_id},
    )


def _stored(data_dir, doc):
    comments_file = data_dir / doc / "comments.jsonl"
    return comments_file.read_text(encoding="utf-8") if comments_file.exists() else ""


@pytest.mark.parametrize(
    "bad_id",
    [
        "line1\nfake: line2",
        "carriage\rreturn",
        "",
        "has space",
        "x" * (storage.COMMENT_ID_MAX_LENGTH + 1),
        "abc\n",
        123,
        1.5,
        True,
        False,
        ["abc"],
        {"a": "b"},
    ],
    ids=[
        "newline",
        "carriage-return",
        "empty",
        "space",
        "too-long",
        "trailing-newline",
        "integer",
        "float",
        "true",
        "false",
        "list",
        "object",
    ],
)
def test_bad_tag_request_id_is_refused_and_nothing_is_stored(client, doc, data_dir, bad_id):
    response = _post(client, doc, bad_id)

    assert response.status_code == 400
    assert response.json() == {"error": "bad comment id"}
    assert _stored(data_dir, doc) == ""


@pytest.mark.parametrize(
    "good_id",
    [
        "0f8fad5bd9cb469fa16570867728950e",
        "0f8fad5b-d9cb-469f-a165-70867728950e",
        "c1700000000000abc123",
        "x" * storage.COMMENT_ID_MAX_LENGTH,
    ],
    ids=["hex-uuid", "dashed-uuid", "fallback-id", "max-length"],
)
def test_valid_tag_request_id_is_kept(client, doc, data_dir, good_id):
    response = _post(client, doc, good_id)

    assert response.status_code == 200
    assert response.json() == {"ok": True, "id": good_id}
    assert f'"id":"{good_id}"' in _stored(data_dir, doc)


@pytest.mark.parametrize("absent", [None, "omitted"], ids=["null", "omitted"])
def test_absent_tag_request_id_is_generated_in_the_valid_format(client, doc, absent):
    body = {"doc": doc, "section_id": "general", "tags": ["done"]}
    if absent != "omitted":
        body["id"] = absent
    response = client.post("/api/tags", json=body)

    assert response.status_code == 200
    assert storage.COMMENT_ID_PATTERN.fullmatch(response.json()["id"])
