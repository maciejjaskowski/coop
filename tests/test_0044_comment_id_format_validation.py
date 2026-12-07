"""ADR 0044: the pi prompt prefix carries the client comment id, so the hub
refuses a client id outside the fixed format and stores nothing for it.
"""

import json
import uuid

import pytest

from interactive_docs import storage


def _post(client, doc, comment_id):
    return client.post(
        "/api/comment",
        json={"doc": doc, "section_id": "general", "text": "hello", "id": comment_id},
    )


def _post_without_id(client, doc):
    return client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hello"})


def _is_generated_id(value):
    return uuid.UUID(hex=value).hex == value


def _stored_ids(data_dir, doc):
    return [json.loads(line)["id"] for line in _stored(data_dir, doc).splitlines()]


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
def test_bad_comment_id_is_refused_and_nothing_is_stored(client, doc, data_dir, bad_id):
    response = _post(client, doc, bad_id)

    assert 400 <= response.status_code < 500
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
def test_valid_comment_id_is_kept(client, doc, data_dir, good_id):
    response = _post(client, doc, good_id)

    assert response.status_code == 200
    assert response.json() == {"ok": True, "id": good_id}
    assert f'"id": "{good_id}"' in _stored(data_dir, doc)


def test_comment_without_id_gets_a_hex_id_that_is_stored_and_returned(client, doc, data_dir):
    response = _post_without_id(client, doc)

    assert response.status_code == 200
    generated_id = response.json()["id"]
    assert _is_generated_id(generated_id)
    assert _stored_ids(data_dir, doc) == [generated_id]


def test_comment_with_null_id_gets_a_hex_id_that_is_stored_and_returned(client, doc, data_dir):
    response = _post(client, doc, None)

    assert response.status_code == 200
    generated_id = response.json()["id"]
    assert _is_generated_id(generated_id)
    assert _stored_ids(data_dir, doc) == [generated_id]
