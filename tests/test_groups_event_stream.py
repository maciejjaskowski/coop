"""ADR 0015: a group is a label plus a lightweight events.jsonl stream --
new_doc on creation into the group, archived on archiving a member (never on
unarchive) -- not a query mechanism over doc content.
"""

import json


def test_creating_doc_into_group_appends_new_doc_event(client, data_dir):
    slug = client.post("/api/docs", json={"title": "Doc One", "group": "eng"}).json()["slug"]

    events_file = data_dir / "_groups" / "eng" / "events.jsonl"
    events = [json.loads(line) for line in events_file.read_text(encoding="utf-8").splitlines()]

    assert len(events) == 1
    assert events[0]["type"] == "new_doc"
    assert events[0]["slug"] == slug
    assert events[0]["group"] == "eng"


def test_archiving_group_member_appends_archived_event_only_on_archive(client, data_dir):
    slug = client.post("/api/docs", json={"title": "Doc Two", "group": "eng"}).json()["slug"]
    events_file = data_dir / "_groups" / "eng" / "events.jsonl"

    client.post("/api/docs/archive", json={"doc": slug, "archived": False})  # unarchive, no-op here
    events_after_unarchive = events_file.read_text(encoding="utf-8").splitlines()
    assert len(events_after_unarchive) == 1  # still just the new_doc event

    client.post("/api/docs/archive", json={"doc": slug, "archived": True})
    events_after_archive = [
        json.loads(line) for line in events_file.read_text(encoding="utf-8").splitlines()
    ]
    assert [e["type"] for e in events_after_archive] == ["new_doc", "archived"]


def test_group_created_with_zero_docs_still_listed(client):
    response = client.post("/api/groups", json={"group": "empty-group"})
    assert response.status_code == 200

    groups = client.get("/api/groups").json()
    assert "empty-group" in groups


def test_docs_filtered_by_group(client):
    in_group = client.post("/api/docs", json={"title": "In Group", "group": "eng"}).json()["slug"]
    client.post("/api/docs", json={"title": "Not In Group"})

    docs = client.get("/api/docs", params={"group": "eng"}).json()
    assert [d["slug"] for d in docs] == [in_group]
