"""ADR 0043: every comments.jsonl line (a plain comment, or a `tag_request`/
`stop_listening`/`task_done` control line) carries a `shared_note` field --
a snapshot of the doc's current `shared_note.text` at write time, same
optional/read-fresh convention as `template_version`
(test_template_version_tagging.py). `PUT /api/shared-note` itself must still
never write a comments.jsonl line (ADR 0036's invariant, unchanged).
"""

import json


def _last_jsonl_line(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return json.loads(lines[-1])


def test_comment_line_carries_shared_note_snapshot(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "stay terse"})

    response = client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["shared_note"] == "stay terse"


def test_comment_line_omits_shared_note_when_doc_has_none(client, doc, data_dir):
    response = client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert "shared_note" not in line


def test_tag_request_line_carries_shared_note_snapshot(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "watch this section"})

    response = client.post(
        "/api/tags", json={"doc": doc, "section_id": "general", "tags": ["done"]}
    )
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["type"] == "tag_request"
    assert line["shared_note"] == "watch this section"


def test_stop_listening_line_carries_shared_note_snapshot(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "a reminder"})
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})

    response = client.post("/api/listeners/clear", json={"doc": doc, "agent_id": "agent-1"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["type"] == "stop_listening"
    assert line["shared_note"] == "a reminder"


def test_task_done_line_carries_shared_note_snapshot(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "task context"})
    task = client.post("/api/tasks", json={"doc": doc, "name": "do a thing"}).json()["task"]

    response = client.post(f"/api/tasks/{task['id']}/complete", json={"doc": doc})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["type"] == "task_done"
    assert line["shared_note"] == "task context"


def test_shared_note_snapshot_reflects_the_latest_save(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "first"})
    client.put("/api/shared-note", json={"doc": doc, "text": "second"})

    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["shared_note"] == "second"


def test_comment_line_carries_empty_shared_note_when_note_cleared(client, doc, data_dir):
    client.put("/api/shared-note", json={"doc": doc, "text": "something"})
    client.put("/api/shared-note", json={"doc": doc, "text": ""})

    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["shared_note"] == ""


def test_put_shared_note_still_never_writes_a_comments_jsonl_line(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"
    before = comments_file.read_bytes() if comments_file.exists() else b""

    client.put("/api/shared-note", json={"doc": doc, "text": "a new reminder"})

    after = comments_file.read_bytes() if comments_file.exists() else b""
    assert after == before
