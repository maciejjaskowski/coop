"""ADR 0016: actions resolve via a three-scope (template/group/doc) merge,
later scopes winning on id collision, server-owned via POST /api/actions.
"""


def test_default_actions_present_with_template_scope(client, doc):
    actions = client.get("/api/actions", params={"doc": doc}).json()
    looks_good = next(a for a in actions if a["id"] == "looks-good")
    assert looks_good["scope"] == "template"
    assert looks_good["text"] == "Looks good."


def test_doc_scoped_action_overrides_template_default(client, doc):
    client.post(
        "/api/actions",
        json={"scope": "doc", "doc": doc, "id": "looks-good", "label": "LGTM", "text": "LGTM!"},
    )

    actions = client.get("/api/actions", params={"doc": doc}).json()
    looks_good = next(a for a in actions if a["id"] == "looks-good")
    assert looks_good["scope"] == "doc"
    assert looks_good["text"] == "LGTM!"


def test_doc_scoped_action_promotes_into_group_additively(client):
    created = client.post("/api/docs", json={"title": "Grouped Doc", "group": "eng"}).json()
    doc = created["slug"]
    client.post(
        "/api/actions",
        json={"scope": "doc", "doc": doc, "id": "custom", "label": "Custom", "text": "Custom text"},
    )

    response = client.post("/api/actions/promote", json={"id": "custom", "doc": doc})
    assert response.status_code == 200

    actions = client.get("/api/actions", params={"doc": doc}).json()
    custom = next(a for a in actions if a["id"] == "custom")
    # Promotion is additive: the doc still sees its own (doc-scoped) copy,
    # not downgraded to "group" just because a group copy now also exists.
    assert custom["scope"] == "doc"

    other_doc = client.post("/api/docs", json={"title": "Sibling Doc", "group": "eng"}).json()["slug"]
    sibling_actions = client.get("/api/actions", params={"doc": other_doc}).json()
    assert next(a for a in sibling_actions if a["id"] == "custom")["scope"] == "group"
