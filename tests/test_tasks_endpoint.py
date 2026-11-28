"""ADR 0039: POST /api/tasks, POST /api/tasks/{id}/status,
POST /api/tasks/{id}/complete, GET /api/tasks.
"""

import json


def test_create_task_returns_task_with_server_generated_fields(client, doc, data_dir):
    response = client.post("/api/tasks", json={"doc": doc, "name": "Fix the thing"})
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    task = body["task"]
    assert task["name"] == "Fix the thing"
    assert task["status"] == "new"
    assert task["source_doc"] == doc
    assert task["id"]
    assert task["created_ts"]
    assert task["updated_ts"] == task["created_ts"]


def test_create_task_missing_name_returns_400(client, doc, data_dir):
    response = client.post("/api/tasks", json={"doc": doc})
    assert response.status_code == 400


def test_create_task_over_six_words_is_rejected_not_truncated(client, doc, data_dir):
    response = client.post(
        "/api/tasks", json={"doc": doc, "name": "one two three four five six seven"}
    )
    assert response.status_code == 400
    assert "6" in response.json()["error"]
    # Must not have been created at all.
    assert client.get("/api/tasks", params={"doc": doc}).json() == []


def test_create_task_exactly_six_words_is_accepted(client, doc, data_dir):
    response = client.post("/api/tasks", json={"doc": doc, "name": "one two three four five six"})
    assert response.status_code == 200


def test_create_task_unknown_doc_returns_404(client, data_dir):
    response = client.post("/api/tasks", json={"doc": "no-such-doc", "name": "x"})
    assert response.status_code == 404


def test_get_tasks_lists_created_tasks(client, doc, data_dir):
    client.post("/api/tasks", json={"doc": doc, "name": "First task"})
    client.post("/api/tasks", json={"doc": doc, "name": "Second task"})

    response = client.get("/api/tasks", params={"doc": doc})
    assert response.status_code == 200
    names = {t["name"] for t in response.json()}
    assert names == {"First task", "Second task"}


def test_get_tasks_unknown_doc_returns_404(client, data_dir):
    assert client.get("/api/tasks", params={"doc": "no-such-doc"}).status_code == 404


def test_get_tasks_missing_file_is_empty_list(client, doc, data_dir):
    # No task ever created for this doc -- tasks.json shouldn't even exist.
    assert not (data_dir / doc / "tasks.json").exists()
    assert client.get("/api/tasks", params={"doc": doc}).json() == []


def test_agent_can_advance_status_through_new_in_progress_review(client, doc, data_dir):
    task = client.post("/api/tasks", json={"doc": doc, "name": "Do the thing"}).json()["task"]

    for status in ("in-progress", "review", "new"):
        response = client.post(f"/api/tasks/{task['id']}/status", json={"doc": doc, "status": status})
        assert response.status_code == 200
        assert response.json()["task"]["status"] == status


def test_agent_setting_status_done_is_rejected(client, doc, data_dir):
    task = client.post("/api/tasks", json={"doc": doc, "name": "Do the thing"}).json()["task"]

    response = client.post(f"/api/tasks/{task['id']}/status", json={"doc": doc, "status": "done"})
    assert response.status_code == 400

    tasks = client.get("/api/tasks", params={"doc": doc}).json()
    assert tasks[0]["status"] == "new"


def test_status_unknown_task_id_returns_404(client, doc, data_dir):
    response = client.post(f"/api/tasks/no-such-id/status", json={"doc": doc, "status": "review"})
    assert response.status_code == 404


def test_complete_sets_status_done(client, doc, data_dir):
    task = client.post("/api/tasks", json={"doc": doc, "name": "Do the thing"}).json()["task"]

    response = client.post(f"/api/tasks/{task['id']}/complete", json={"doc": doc})
    assert response.status_code == 200
    assert response.json()["task"]["status"] == "done"

    tasks = client.get("/api/tasks", params={"doc": doc}).json()
    assert tasks[0]["status"] == "done"


def test_complete_unknown_task_id_returns_404(client, doc, data_dir):
    response = client.post("/api/tasks/no-such-id/complete", json={"doc": doc})
    assert response.status_code == 404


def test_complete_appends_task_done_control_line(client, doc, data_dir):
    task = client.post("/api/tasks", json={"doc": doc, "name": "Do the thing"}).json()["task"]

    response = client.post(f"/api/tasks/{task['id']}/complete", json={"doc": doc})
    assert response.status_code == 200

    comments_file = data_dir / doc / "comments.jsonl"
    lines = [json.loads(line) for line in comments_file.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 1
    assert lines[0]["type"] == "task_done"
    assert lines[0]["doc"] == doc
    assert lines[0]["task_id"] == task["id"]
    assert lines[0]["id"]
    assert lines[0]["ts"]


def test_done_is_only_reachable_via_complete_endpoint(client, doc, data_dir):
    # There is no way, via the agent-facing creation/status endpoints, to
    # ever produce a task with status "done".
    task = client.post("/api/tasks", json={"doc": doc, "name": "Do the thing"}).json()["task"]
    assert task["status"] != "done"

    for status in ("new", "in-progress", "review", "done"):
        response = client.post(f"/api/tasks/{task['id']}/status", json={"doc": doc, "status": status})
        if status == "done":
            assert response.status_code == 400
        else:
            assert response.status_code == 200
            assert response.json()["task"]["status"] == status

    tasks = client.get("/api/tasks", params={"doc": doc}).json()
    assert tasks[0]["status"] != "done"
