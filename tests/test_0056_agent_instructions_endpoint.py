"""ADR 0056: per-doc agent instructions. Variants are stored per doc, exactly
one is active, the agent reads the active one, and a change appends one
control line. GET /api/instructions (ADR 0022) stays as it is.
"""

import json

from interactive_docs.agent_instructions import HOOK_EVENTS

URL = "/api/agent-instructions"


def variant(name, text="", active=False, **extra):
    return {"name": name, "text": text, "active": active, **extra}


def put(client, doc, variants):
    return client.put(URL, json={"doc": doc, "variants": variants})


def control_lines(data_dir, doc):
    path = data_dir / doc / "comments.jsonl"
    if not path.exists():
        return []
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    return [line for line in lines if line.get("type") == "agent_instructions_changed"]


def test_0056_new_doc_has_no_variants_and_no_active_text(client, doc):
    body = client.get(URL, params={"doc": doc}).json()
    assert body["variants"] == []
    assert body["active"] is None
    assert body["hook_events"] == list(HOOK_EVENTS)


def test_0056_saved_variants_are_returned_with_the_active_one(client, doc):
    response = put(client, doc, [variant("terse", "Be terse.", True), variant("long", "Be long.")])
    assert response.status_code == 200
    body = client.get(URL, params={"doc": doc}).json()
    assert [v["name"] for v in body["variants"]] == ["terse", "long"]
    assert body["active"]["text"] == "Be terse."
    assert body["active"]["id"]


def test_0056_two_active_variants_are_refused(client, doc):
    response = put(client, doc, [variant("a", "x", True), variant("b", "y", True)])
    assert response.status_code == 400


def test_0056_variants_without_an_active_one_are_refused(client, doc):
    assert put(client, doc, [variant("a", "x")]).status_code == 400


def test_0056_empty_list_clears_instructions(client, doc):
    put(client, doc, [variant("a", "x", True)])
    assert put(client, doc, []).status_code == 200
    assert client.get(URL, params={"doc": doc}).json()["active"] is None


def test_0056_duplicate_variant_ids_are_refused(client, doc):
    same = [variant("a", "x", True, id="one"), variant("b", "y", id="one")]
    assert put(client, doc, same).status_code == 400


def test_0056_unknown_doc_and_bad_slug(client, data_dir):
    assert client.get(URL, params={"doc": "nope"}).status_code == 404
    assert client.get(URL, params={"doc": "../x"}).status_code == 400
    assert put(client, "nope", []).status_code == 404


def test_0056_invalid_variant_is_dropped_on_read(client, doc, data_dir):
    stored = {
        "variants": [
            {"id": "ok", "name": "ok", "text": "fine", "active": True},
            {"id": "bad", "text": "no name", "active": False},
            "junk",
        ]
    }
    (data_dir / doc / "agent_instructions.json").write_text(json.dumps(stored), encoding="utf-8")
    body = client.get(URL, params={"doc": doc}).json()
    assert [v["id"] for v in body["variants"]] == ["ok"]
    assert body["active"]["text"] == "fine"


def test_0056_corrupt_file_reads_as_empty(client, doc, data_dir):
    (data_dir / doc / "agent_instructions.json").write_text("{not json", encoding="utf-8")
    assert client.get(URL, params={"doc": doc}).json()["variants"] == []


def test_0056_two_active_on_disk_read_as_one_active(client, doc, data_dir):
    stored = {
        "variants": [
            {"id": "a", "name": "a", "text": "1", "active": True},
            {"id": "b", "name": "b", "text": "2", "active": True},
        ]
    }
    (data_dir / doc / "agent_instructions.json").write_text(json.dumps(stored), encoding="utf-8")
    body = client.get(URL, params={"doc": doc}).json()
    assert [v["active"] for v in body["variants"]] == [True, False]


def test_0056_hooks_keep_known_events_only(client, doc):
    hooks = {"before_reply": "check", "on_stop": "summarise", "unknown": "x", "on_comment": ""}
    put(client, doc, [variant("a", "x", True, hooks=hooks)])
    stored = client.get(URL, params={"doc": doc}).json()["active"]["hooks"]
    assert stored == {"before_reply": "check", "on_stop": "summarise"}


def test_0056_a_change_appends_one_control_line(client, doc, data_dir):
    put(client, doc, [variant("a", "x", True)])
    lines = control_lines(data_dir, doc)
    assert len(lines) == 1
    assert lines[0]["doc"] == doc
    assert lines[0]["id"]


def test_0056_saving_the_same_content_appends_no_control_line(client, doc, data_dir):
    first = put(client, doc, [variant("a", "x", True)]).json()
    again = put(client, doc, first["variants"])
    assert again.json()["changed"] is False
    assert len(control_lines(data_dir, doc)) == 1


def test_0056_control_line_keeps_comments_jsonl_append_only(client, doc, data_dir):
    put(client, doc, [variant("a", "x", True)])
    before = (data_dir / doc / "comments.jsonl").read_bytes()
    put(client, doc, [variant("a", "y", True)])
    after = (data_dir / doc / "comments.jsonl").read_bytes()
    assert after.startswith(before)
    assert len(control_lines(data_dir, doc)) == 2


def test_0056_instructions_are_not_part_of_state_or_shared_note(client, doc):
    put(client, doc, [variant("a", "secret rule", True)])
    assert "secret rule" not in json.dumps(client.get("/api/state", params={"doc": doc}).json())


def test_0056_get_api_instructions_is_unchanged(client, doc):
    before = client.get("/api/instructions")
    put(client, doc, [variant("a", "x", True)])
    after = client.get("/api/instructions")
    assert after.status_code == before.status_code
    assert after.text == before.text


def test_0056_missing_variants_key_is_refused(client, doc):
    assert client.put(URL, json={"doc": doc}).status_code == 400


def _limits(client, doc):
    return client.get(URL, params={"doc": doc}).json()["limits"]


def test_0056_limits_are_returned_from_config(client, doc):
    limits = _limits(client, doc)
    assert set(limits) == {"max_variants", "max_name_length", "max_text_length", "max_hook_text_length"}
    assert all(value > 0 for value in limits.values())


def test_0056_too_many_variants_are_refused(client, doc):
    limit = _limits(client, doc)["max_variants"]
    variants = [variant(f"v{i}", "x", i == 0) for i in range(limit + 1)]
    response = put(client, doc, variants)
    assert response.status_code == 400
    assert "variants" in response.json()["error"]
    assert put(client, doc, variants[:limit]).status_code == 200


def test_0056_too_long_name_is_refused(client, doc):
    limit = _limits(client, doc)["max_name_length"]
    assert put(client, doc, [variant("n" * (limit + 1), "x", True)]).status_code == 400
    assert put(client, doc, [variant("n" * limit, "x", True)]).status_code == 200


def test_0056_too_long_text_is_refused(client, doc):
    limit = _limits(client, doc)["max_text_length"]
    assert put(client, doc, [variant("a", "t" * (limit + 1), True)]).status_code == 400
    assert put(client, doc, [variant("a", "t" * limit, True)]).status_code == 200


def test_0056_too_long_hook_text_is_refused(client, doc):
    limit = _limits(client, doc)["max_hook_text_length"]
    too_long = variant("a", "x", True, hooks={"on_stop": "h" * (limit + 1)})
    assert put(client, doc, [too_long]).status_code == 400
    fits = variant("a", "x", True, hooks={"on_stop": "h" * limit})
    assert put(client, doc, [fits]).status_code == 200


def test_0056_refused_save_writes_no_control_line(client, doc, data_dir):
    limit = _limits(client, doc)["max_text_length"]
    put(client, doc, [variant("a", "t" * (limit + 1), True)])
    assert control_lines(data_dir, doc) == []


def test_0056_limit_can_be_overridden_by_env(monkeypatch):
    from interactive_docs import storage

    monkeypatch.setenv("INTERACTIVE_DOCS_AGENT_INSTRUCTIONS_MAX_VARIANTS", "3")
    section = storage.load_section(storage.CODE_DIR / "config.yaml", "agent_instructions", storage.AgentInstructionsConfig)
    assert section.max_variants == 3
