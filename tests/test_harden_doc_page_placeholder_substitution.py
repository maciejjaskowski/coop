import json

from interactive_docs import storage

PLACEHOLDER_TITLES = ["{{SENSITIVE_MODE}}", "{{DOC_SLUG}}", "{{OUTBOX_CONFIG}}", "{{DRAFTS_CONFIG}}", "{{UI_CONFIG}}"]


def test_title_with_placeholders_is_shown_literally(page_for, title_h1_class):
    for title in PLACEHOLDER_TITLES:
        page = page_for(title)
        assert f"<title>{title}</title>" in page
        assert f'<h1 class="{title_h1_class}">{title}</h1>' in page


def test_title_placeholder_is_not_substituted_with_config(page_for):
    title = "{{OUTBOX_CONFIG}}"
    config_json = storage.OUTBOX.model_dump_json()
    page = page_for(title)
    assert page.count(title) > 0
    assert page.count(config_json) == page_for("plain").count(config_json)
    assert page.count(config_json) > 0


def test_slug_outside_allowed_set_is_not_served(client):
    hostile_slug = 'x";window.__pwn_slug=1;"'
    hostile_dir = storage.DATA_DIR / hostile_slug
    hostile_dir.mkdir()
    (hostile_dir / "state.json").write_text(json.dumps({"title": "t", "sections": []}))
    assert client.get(f"/{hostile_slug}/doc.html").status_code == 404


def test_legacy_slug_with_uppercase_and_underscore_is_not_served(client):
    legacy_slug = "Legacy_Doc"
    legacy_dir = storage.DATA_DIR / legacy_slug
    legacy_dir.mkdir()
    (legacy_dir / "state.json").write_text(json.dumps({"title": "t", "sections": []}))
    assert client.get(f"/{legacy_slug}/doc.html").status_code == 404
