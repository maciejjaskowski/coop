"""ADR 0030: agent-initiated POST /api/section and POST /api/item -- the
server slugifies/dedupes ids and writes state.json, the agent no longer does
that by hand.
"""

from interactive_docs.storage import _load_doc_state


def test_post_section_creates_top_level_section_and_bumps_version(client, doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    response = client.post("/api/section", json={"doc": doc, "title": "New Section"})
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["id"] == "new-section"

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    new_section = reloaded.sections[-1]
    assert new_section.id == "new-section"
    assert new_section.title == "New Section"
    assert new_section.html == ""
    assert new_section.comments == []
    assert new_section.replies == []


def test_post_section_html_defaults_to_empty_string_when_omitted(client, doc, data_dir):
    response = client.post("/api/section", json={"doc": doc, "title": "No Html"})
    assert response.status_code == 200
    reloaded = _load_doc_state(doc)
    assert reloaded.sections[-1].html == ""


def test_post_section_id_collision_deduped(client, doc, data_dir):
    client.post("/api/section", json={"doc": doc, "title": "Dup"})
    response = client.post("/api/section", json={"doc": doc, "title": "Dup"})
    assert response.status_code == 200
    assert response.json()["id"] == "dup-2"

    response = client.post("/api/section", json={"doc": doc, "title": "Dup"})
    assert response.status_code == 200
    assert response.json()["id"] == "dup-3"


def test_post_section_unknown_doc_returns_404(client, data_dir):
    response = client.post("/api/section", json={"doc": "no-such-doc", "title": "x"})
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_post_section_missing_title_returns_400(client, doc, data_dir):
    response = client.post("/api/section", json={"doc": doc})
    assert response.status_code == 400


def test_post_item_creates_item_under_top_level_section(client, doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    response = client.post(
        "/api/item", json={"doc": doc, "parent_id": "general", "title": "New Item"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == "new-item"

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1
    general = next(s for s in reloaded.sections if s.id == "general")
    assert len(general.items) == 1
    item = general.items[0]
    assert item.id == "new-item"
    assert item.title == "New Item"
    assert item.html == ""
    assert item.comments == []
    assert item.replies == []


def test_post_item_resolves_nested_parent_at_depth_greater_than_one(client, doc, data_dir):
    # general -> level-1 -> level-2, then post an item under level-2.
    r1 = client.post("/api/item", json={"doc": doc, "parent_id": "general", "title": "Level 1"})
    assert r1.status_code == 200
    r2 = client.post("/api/item", json={"doc": doc, "parent_id": "level-1", "title": "Level 2"})
    assert r2.status_code == 200

    response = client.post(
        "/api/item", json={"doc": doc, "parent_id": "level-2", "title": "Deep Item"}
    )
    assert response.status_code == 200
    assert response.json()["id"] == "deep-item"

    reloaded = _load_doc_state(doc)
    general = next(s for s in reloaded.sections if s.id == "general")
    level_1 = next(i for i in general.items if i.id == "level-1")
    level_2 = next(i for i in level_1.items if i.id == "level-2")
    assert len(level_2.items) == 1
    assert level_2.items[0].id == "deep-item"


def test_post_item_id_collision_deduped_document_wide(client, doc, data_dir):
    client.post("/api/section", json={"doc": doc, "title": "Dup"})
    response = client.post("/api/item", json={"doc": doc, "parent_id": "general", "title": "Dup"})
    assert response.status_code == 200
    assert response.json()["id"] == "dup-2"


def test_post_item_unknown_doc_returns_404(client, data_dir):
    response = client.post(
        "/api/item", json={"doc": "no-such-doc", "parent_id": "general", "title": "x"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}


def test_post_item_unknown_parent_id_returns_404(client, doc, data_dir):
    response = client.post(
        "/api/item", json={"doc": doc, "parent_id": "no-such-parent", "title": "x"}
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown parent_id"}


def test_post_item_missing_fields_returns_400(client, doc, data_dir):
    response = client.post("/api/item", json={"doc": doc, "parent_id": "general"})
    assert response.status_code == 400


def test_post_section_transliterates_polish_diacritics(client, doc, data_dir):
    # storage._slugify transliterates (NFKD + strip combining marks, plus a
    # manual l/L map for "ł"/"Ł") rather than dropping non-ASCII letters, so
    # "Zażółć gęślą" slugifies to "zazolc-gesla", not "za-ó-g-l".
    # ("Notatka wspólna" itself isn't used here: every doc already has a
    # "notatka-wspolna" section by default (ADR 0036), which would dedupe
    # this call to "notatka-wspolna-2" and defeat the assertion.)
    response = client.post("/api/section", json={"doc": doc, "title": "Zażółć gęślą"})
    assert response.status_code == 200
    assert response.json()["id"] == "zazolc-gesla"
