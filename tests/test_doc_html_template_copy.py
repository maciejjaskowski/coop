"""ADR superseding 0007: GET /<slug>/doc.html is served live from
_template/doc.html, with {{DOC_TITLE}}/{{DOC_SLUG}} substituted per-request --
POST /api/docs no longer writes a per-doc doc.html copy at creation time.
"""

from pathlib import Path

from interactive_docs import storage
from interactive_docs.routes_docs import NOT_FOUND_STATUS_CODE

TEMPLATE_SOURCE = (
    Path(__file__).resolve().parent.parent / "_template" / "doc.html"
).read_text(encoding="utf-8").replace("{{OUTBOX_CONFIG}}", storage.OUTBOX.model_dump_json()).replace("{{DRAFTS_CONFIG}}", storage.DRAFTS.model_dump_json()).replace("{{UI_CONFIG}}", storage.UI.model_dump_json())


def test_doc_creation_does_not_write_a_doc_html_copy(client, data_dir):
    response = client.post("/api/docs", json={"title": "My New Doc"})
    slug = response.json()["slug"]

    assert not (data_dir / slug / "doc.html").exists()


def test_doc_html_is_served_live_with_placeholders_substituted(client, data_dir):
    response = client.post("/api/docs", json={"title": "My New Doc"})
    slug = response.json()["slug"]

    page = client.get(f"/{slug}/doc.html")

    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    assert "{{DOC_TITLE}}" not in page.text
    assert "{{DOC_SLUG}}" not in page.text
    assert "My New Doc" in page.text
    assert slug in page.text
    from interactive_docs import storage
    sensitive_val = "1" if storage.SENSITIVE else "0"
    expected = TEMPLATE_SOURCE.replace("{{DOC_TITLE}}", "My New Doc").replace("{{DOC_SLUG}}", slug).replace("{{SENSITIVE_MODE}}", sensitive_val)
    assert page.text == expected


def test_each_doc_gets_its_own_substitution_without_a_copy_on_disk(client, data_dir):
    first_slug = client.post("/api/docs", json={"title": "First Doc"}).json()["slug"]
    second_slug = client.post("/api/docs", json={"title": "Second Doc"}).json()["slug"]

    first_html = client.get(f"/{first_slug}/doc.html").text
    second_html = client.get(f"/{second_slug}/doc.html").text

    assert "First Doc" in first_html
    assert "First Doc" not in second_html
    assert "Second Doc" in second_html
    assert "Second Doc" not in first_html
    assert not (data_dir / first_slug / "doc.html").exists()
    assert not (data_dir / second_slug / "doc.html").exists()


def test_doc_html_reflects_current_template_without_needing_a_copy(client, data_dir, tmp_path, monkeypatch):
    slug = client.post("/api/docs", json={"title": "Live Doc"}).json()["slug"]

    # Simulate the template changing after the doc was created -- a live
    # proxy must reflect this immediately, with no re-copy step needed. Points
    # storage.TEMPLATE_DIR at an isolated tmp copy so the repo's real
    # _template/doc.html is never touched.
    from interactive_docs import storage

    patched_template_dir = tmp_path / "_template"
    patched_template_dir.mkdir()
    (patched_template_dir / "doc.html").write_text(
        TEMPLATE_SOURCE + "\n<!-- patched after doc creation -->\n", encoding="utf-8"
    )
    monkeypatch.setattr(storage, "TEMPLATE_DIR", patched_template_dir)

    page = client.get(f"/{slug}/doc.html")
    assert "<!-- patched after doc creation -->" in page.text


def test_doc_html_404s_for_unknown_slug(client, data_dir):
    response = client.get("/does-not-exist/doc.html")

    assert response.status_code == NOT_FOUND_STATUS_CODE


def test_template_has_no_subthread_or_nested_item_ui():
    assert "sub-thread" not in TEMPLATE_SOURCE.lower()
    assert "subthread" not in TEMPLATE_SOURCE.lower()
    assert "itemHtml" not in TEMPLATE_SOURCE
