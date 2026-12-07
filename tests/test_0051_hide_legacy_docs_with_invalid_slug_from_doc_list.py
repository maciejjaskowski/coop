import json

from interactive_docs import storage

LEGACY_SLUG = "Legacy_Doc"
VALID_SLUG = "valid-doc"


def write_doc(slug):
    doc_dir = storage.DATA_DIR / slug
    doc_dir.mkdir()
    (doc_dir / "state.json").write_text(json.dumps({"title": "t", "sections": []}))


def listed_slugs(client, archived="0"):
    return [doc["slug"] for doc in client.get(f"/api/docs?archived={archived}").json()]


def test_doc_with_invalid_slug_is_not_listed(client):
    write_doc(LEGACY_SLUG)
    write_doc(VALID_SLUG)
    assert listed_slugs(client) == [VALID_SLUG]


def test_archived_doc_with_invalid_slug_is_not_listed(client):
    write_doc(LEGACY_SLUG)
    storage.archived_marker(LEGACY_SLUG).touch()
    assert listed_slugs(client, archived="1") == []
