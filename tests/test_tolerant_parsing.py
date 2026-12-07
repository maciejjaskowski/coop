"""ADR 0021: a malformed nested entry (comment/reply/section missing a
required field) is dropped per-entry, never fails the whole doc. See
server.py's _drop_invalid/_drop_invalid_replies field validators.
"""

import json


def test_malformed_comment_dropped_rest_of_doc_still_loads(client, doc, data_dir):
    state_file = data_dir / doc / "state.json"
    raw = json.loads(state_file.read_text(encoding="utf-8"))
    raw["sections"][0]["comments"] = [
        {"id": "ok-1", "text": "a valid comment"},
        {"id": "bad-1"},  # missing required "text"
    ]
    state_file.write_text(json.dumps(raw), encoding="utf-8")

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200

    comments = response.json()["sections"][0]["comments"]
    assert [c["id"] for c in comments] == ["ok-1"]


def test_malformed_reply_dropped_but_legacy_string_reply_kept(client, doc, data_dir):
    state_file = data_dir / doc / "state.json"
    raw = json.loads(state_file.read_text(encoding="utf-8"))
    raw["sections"][0]["replies"] = [
        {"id": "ok-1", "text": "a valid reply"},
        {"id": "bad-1"},  # missing required "text"
        "a legacy bare-string reply",
    ]
    state_file.write_text(json.dumps(raw), encoding="utf-8")

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200

    replies = response.json()["sections"][0]["replies"]
    assert replies == [
        {"id": "ok-1", "text": "a valid reply"},
        "a legacy bare-string reply",
    ]


def test_malformed_section_dropped_other_sections_still_load(client, doc, data_dir):
    state_file = data_dir / doc / "state.json"
    raw = json.loads(state_file.read_text(encoding="utf-8"))
    raw["sections"].append({"title": "no id here"})  # missing required "id"
    state_file.write_text(json.dumps(raw), encoding="utf-8")

    response = client.get("/api/state", params={"doc": doc})
    assert response.status_code == 200

    sections = response.json()["sections"]
    assert "no id here" not in [s.get("title") for s in sections]
    assert {s["id"] for s in sections} == {"general", "artifacts", "notatka-wspolna"}

    # The doc as a whole (not just /api/state) survives the malformed entry
    # too -- /api/docs re-parses the same state.json to build its listing.
    docs = client.get("/api/docs").json()
    assert doc in [d["slug"] for d in docs]


def test_legacy_nested_items_load_and_survive_untouched(client, doc, data_dir):
    state_file = data_dir / doc / "state.json"
    raw = json.loads(state_file.read_text(encoding="utf-8"))
    raw["sections"][0]["items"] = [
        {"id": "old-item", "title": "Old", "html": "<p>x</p>", "items": [{"id": "old-nested", "title": "Deep", "html": ""}]}
    ]
    state_file.write_text(json.dumps(raw), encoding="utf-8")

    response = client.get("/api/state", params={"doc": doc})

    assert response.status_code == 200
    items = response.json()["sections"][0]["items"]
    assert [i["id"] for i in items] == ["old-item"]
    assert [i["id"] for i in items[0]["items"]] == ["old-nested"]
    assert json.loads(state_file.read_text(encoding="utf-8"))["sections"][0]["items"][0]["id"] == "old-item"
