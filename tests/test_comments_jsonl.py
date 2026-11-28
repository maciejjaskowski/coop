"""ADR 0006: comments.jsonl is append-only. ADR 0001: comments flow through
their own channel, never by writing state.json directly.
"""


def test_comment_post_appends_without_rewriting_prior_lines(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"

    response = client.post(
        "/api/comment", json={"doc": doc, "section_id": "general", "text": "first"}
    )
    assert response.status_code == 200
    before = comments_file.read_bytes()

    response = client.post(
        "/api/comment", json={"doc": doc, "section_id": "general", "text": "second"}
    )
    assert response.status_code == 200
    after = comments_file.read_bytes()

    assert after.startswith(before), "prior lines must be byte-identical after an append"
    assert after != before
    assert len(after.decode("utf-8").splitlines()) == 2


def test_comment_post_never_touches_state_json(client, doc, data_dir):
    state_file = data_dir / doc / "state.json"
    before = state_file.read_bytes()

    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})

    assert state_file.read_bytes() == before
