"""ADR 0034: a doc's notes.json is structurally invisible to the agent --
CRUD lives entirely in routes_notes.py/notes.py, and no agent-facing route
or module ever reads/writes notes.json.
"""

import ast
from pathlib import Path

import pytest

from interactive_docs import groups, routes_actions, routes_comments, routes_docs, storage

SRC_DIR = Path(__file__).resolve().parent.parent / "src" / "interactive_docs"


def test_create_note_returns_note_with_server_generated_fields(client, doc, data_dir):
    response = client.post("/api/notes", json={"doc": doc, "title": "Shopping list", "body": "- eggs"})
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    note = body["note"]
    assert note["title"] == "Shopping list"
    assert note["body"] == "- eggs"
    assert note["id"]
    assert note["created_ts"]
    assert note["updated_ts"] == note["created_ts"]


def test_get_notes_lists_created_notes(client, doc, data_dir):
    client.post("/api/notes", json={"doc": doc, "title": "First", "body": "a"})
    client.post("/api/notes", json={"doc": doc, "title": "Second", "body": "b"})

    response = client.get("/api/notes", params={"doc": doc})
    assert response.status_code == 200
    titles = {note["title"] for note in response.json()}
    assert titles == {"First", "Second"}


def test_edit_note_updates_only_present_fields(client, doc, data_dir):
    created = client.post("/api/notes", json={"doc": doc, "title": "Old", "body": "old body"}).json()["note"]

    response = client.put(f"/api/notes/{created['id']}", json={"doc": doc, "title": "New title"})
    assert response.status_code == 200
    updated = response.json()["note"]
    assert updated["title"] == "New title"
    assert updated["body"] == "old body"
    assert updated["updated_ts"] >= created["updated_ts"]


def test_delete_note_removes_it(client, doc, data_dir):
    created = client.post("/api/notes", json={"doc": doc, "title": "Temp", "body": ""}).json()["note"]

    response = client.delete(f"/api/notes/{created['id']}", params={"doc": doc})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    remaining = client.get("/api/notes", params={"doc": doc}).json()
    assert remaining == []


def test_delete_unknown_note_id_returns_404(client, doc, data_dir):
    response = client.delete("/api/notes/no-such-note", params={"doc": doc})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown note_id"}


def test_notes_unknown_doc_returns_404(client, data_dir):
    assert client.get("/api/notes", params={"doc": "no-such-doc"}).status_code == 404
    assert (
        client.post("/api/notes", json={"doc": "no-such-doc", "title": "x"}).status_code == 404
    )


def test_create_note_missing_title_returns_400(client, doc, data_dir):
    response = client.post("/api/notes", json={"doc": doc})
    assert response.status_code == 400


def test_notes_json_is_its_own_file_separate_from_state_json(client, doc, data_dir):
    client.post("/api/notes", json={"doc": doc, "title": "Note", "body": "body"})
    assert (data_dir / doc / "notes.json").exists()

    state = storage._load_doc_state(doc)
    assert "notes" not in state.model_dump()


# --- The structural "agent never touches notes.json" invariant itself. ---


def test_agent_facing_endpoints_never_modify_notes_json(client, doc, data_dir):
    client.post("/api/notes", json={"doc": doc, "title": "Private note", "body": "do not touch"})
    notes_file = data_dir / doc / "notes.json"
    before = notes_file.read_text(encoding="utf-8")

    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})
    client.post("/api/reply", json={"doc": doc, "section_id": "general", "text": "reply"})
    client.post("/api/section", json={"doc": doc, "title": "New section"})
    client.get("/api/state", params={"doc": doc})
    client.get("/api/instructions")

    after = notes_file.read_text(encoding="utf-8")
    assert after == before


@pytest.mark.parametrize("module", [routes_comments, routes_docs, routes_actions, groups, storage])
def test_agent_facing_modules_do_not_import_notes_module(module):
    # ADR 0034: static/source-level backstop for the same guarantee tach.toml
    # enforces at the build-boundary level -- parses each agent-facing
    # module's own source for any `import interactive_docs.notes` or
    # `from interactive_docs import notes` statement.
    source = Path(module.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not any(alias.name == "interactive_docs.notes" for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            if node.module == "interactive_docs":
                assert not any(alias.name == "notes" for alias in node.names)
            else:
                assert node.module != "interactive_docs.notes"


def test_tach_toml_does_not_grant_notes_access_to_agent_facing_modules():
    tach_toml = (SRC_DIR.parent.parent / "tach.toml").read_text(encoding="utf-8")
    import tomllib

    config = tomllib.loads(tach_toml)
    agent_facing = {
        "interactive_docs.routes_comments",
        "interactive_docs.routes_docs",
        "interactive_docs.routes_actions",
        "interactive_docs.groups",
        "interactive_docs.storage",
    }
    for module in config["modules"]:
        if module["path"] in agent_facing:
            assert "interactive_docs.notes" not in module.get("depends_on", [])
