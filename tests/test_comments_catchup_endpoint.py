"""ADR 0029: GET /api/comments lets an agent catch up on comments.jsonl
lines it may have missed (e.g. a Monitor watch that expired), without
needing a continuously-running `tail -F` process.
"""

import json


def _ids(comments_file):
    return [json.loads(line)["id"] for line in comments_file.read_text().splitlines()]


def test_no_since_id_returns_everything(client, doc, data_dir):
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "first"})
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "second"})

    response = client.get(f"/api/comments?doc={doc}")
    assert response.status_code == 200
    lines = response.json()
    assert len(lines) == 2
    assert lines[0]["text"] == "first"
    assert lines[1]["text"] == "second"


def test_since_id_mid_file_returns_only_the_tail(client, doc, data_dir):
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "first"})
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "second"})
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "third"})

    comments_file = data_dir / doc / "comments.jsonl"
    second_id = _ids(comments_file)[1]

    response = client.get(f"/api/comments?doc={doc}&since_id={second_id}")
    assert response.status_code == 200
    lines = response.json()
    assert len(lines) == 1
    assert lines[0]["text"] == "third"


def test_since_id_is_last_line_returns_empty_array(client, doc, data_dir):
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "only"})
    comments_file = data_dir / doc / "comments.jsonl"
    last_id = _ids(comments_file)[-1]

    response = client.get(f"/api/comments?doc={doc}&since_id={last_id}")
    assert response.status_code == 200
    assert response.json() == []


def test_unknown_since_id_returns_404_with_first_and_last_id(client, doc, data_dir):
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "first"})
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "second"})
    comments_file = data_dir / doc / "comments.jsonl"
    ids = _ids(comments_file)

    response = client.get(f"/api/comments?doc={doc}&since_id=no-such-id")
    assert response.status_code == 404
    body = response.json()
    assert body["error"] == "unknown since_id"
    assert body["first_id"] == ids[0]
    assert body["last_id"] == ids[-1]


def test_unknown_doc_returns_404(client, data_dir):
    response = client.get("/api/comments?doc=no-such-doc")
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_empty_comments_jsonl_no_since_id_returns_empty_array(client, doc, data_dir):
    response = client.get(f"/api/comments?doc={doc}")
    assert response.status_code == 200
    assert response.json() == []


def test_empty_comments_jsonl_unknown_since_id_returns_null_first_and_last_id(client, doc, data_dir):
    response = client.get(f"/api/comments?doc={doc}&since_id=anything")
    assert response.status_code == 404
    assert response.json() == {"error": "unknown since_id", "first_id": None, "last_id": None}
