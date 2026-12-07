"""Sensitive Information Mode (INTERACTIVE_DOCS_SENSITIVE env var): when the hub
carries sensitive content (the default), API responses and served doc assets
get Cache-Control: no-store, and HTML shell pages receive a {{SENSITIVE_MODE}}
placeholder injection so the browser can adapt its own behavior accordingly.
"""

from pathlib import Path

from interactive_docs import storage

TEMPLATE_SOURCE = (
    Path(__file__).resolve().parent.parent / "_template" / "doc.html"
).read_text(encoding="utf-8").replace("{{OUTBOX_CONFIG}}", storage.OUTBOX.model_dump_json()).replace("{{DRAFTS_CONFIG}}", storage.DRAFTS.model_dump_json()).replace("{{UI_CONFIG}}", storage.UI.model_dump_json())


# --- Cache-Control: no-store on API responses (default sensitive=True) ---


def test_api_docs_response_has_no_store_when_sensitive(client):
    response = client.get("/api/docs")

    assert response.status_code == 200
    assert response.headers.get("cache-control") == "no-store"


def test_api_state_response_has_no_store_when_sensitive(client, doc):
    response = client.get("/api/state", params={"doc": doc})

    assert response.status_code == 200
    assert response.headers.get("cache-control") == "no-store"


def test_api_post_response_has_no_store_when_sensitive(client):
    response = client.post("/api/docs", json={"title": "Sensitive Doc"})

    assert response.status_code == 200
    assert response.headers.get("cache-control") == "no-store"


# --- No Cache-Control: no-store when sensitive=False ---


def test_api_response_has_no_no_store_when_not_sensitive(client, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", False)

    response = client.get("/api/docs")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


# --- HTML pages never get no-store regardless of mode ---


def test_index_html_has_no_no_store(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


def test_index_html_explicit_path_has_no_no_store(client):
    response = client.get("/index.html")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


def test_archive_html_has_no_no_store(client):
    response = client.get("/archive.html")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


def test_archive_path_has_no_no_store(client):
    response = client.get("/archive")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


def test_doc_html_has_no_no_store(client, doc):
    response = client.get(f"/{doc}/doc.html")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


# --- Attachment/upload responses get no-store when sensitive ---


def test_attachment_response_has_no_store_when_sensitive(client, doc, data_dir):
    attachments_dir = data_dir / doc / "attachments"
    attachments_dir.mkdir(parents=True)
    (attachments_dir / "report.txt").write_text("secret data", encoding="utf-8")

    response = client.get(f"/{doc}/attachments/report.txt")

    assert response.status_code == 200
    assert response.headers.get("cache-control") == "no-store"


def test_upload_response_has_no_store_when_sensitive(client, doc, data_dir):
    uploads_dir = data_dir / doc / "uploads"
    uploads_dir.mkdir(parents=True)
    (uploads_dir / "photo.png").write_bytes(b"\x89PNG\r\n")

    response = client.get(f"/{doc}/uploads/photo.png")

    assert response.status_code == 200
    assert response.headers.get("cache-control") == "no-store"


def test_attachment_response_has_no_no_store_when_not_sensitive(client, doc, data_dir, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", False)
    attachments_dir = data_dir / doc / "attachments"
    attachments_dir.mkdir(parents=True)
    (attachments_dir / "report.txt").write_text("secret data", encoding="utf-8")

    response = client.get(f"/{doc}/attachments/report.txt")

    assert response.status_code == 200
    assert response.headers.get("cache-control") != "no-store"


# --- {{SENSITIVE_MODE}} placeholder injection ---


def test_doc_html_has_sensitive_mode_placeholder_replaced(client, doc):
    response = client.get(f"/{doc}/doc.html")

    assert response.status_code == 200
    assert "{{SENSITIVE_MODE}}" not in response.text
    assert response.text.count('"1"') >= 1 or "1" in response.text


def test_doc_html_sensitive_mode_is_1_when_sensitive(client, doc):
    response = client.get(f"/{doc}/doc.html")

    # The template must have {{SENSITIVE_MODE}} replaced with "1"
    expected = (
        TEMPLATE_SOURCE.replace("{{DOC_SLUG}}", doc)
        .replace("{{DOC_TITLE}}", "Test Doc")
        .replace("{{SENSITIVE_MODE}}", "1")
    )
    assert response.text == expected


def test_doc_html_sensitive_mode_is_0_when_not_sensitive(client, doc, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", False)

    response = client.get(f"/{doc}/doc.html")

    expected = (
        TEMPLATE_SOURCE.replace("{{DOC_SLUG}}", doc)
        .replace("{{DOC_TITLE}}", "Test Doc")
        .replace("{{SENSITIVE_MODE}}", "0")
    )
    assert response.text == expected


def test_index_html_has_sensitive_mode_placeholder_replaced(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "{{SENSITIVE_MODE}}" not in response.text


def test_archive_html_has_sensitive_mode_placeholder_replaced(client):
    response = client.get("/archive.html")

    assert response.status_code == 200
    assert "{{SENSITIVE_MODE}}" not in response.text


# --- Config reads env correctly ---


def test_sensitive_defaults_to_true():
    assert storage.Config().sensitive is True


def test_sensitive_config_field_accepts_false():
    config = storage.Config(sensitive=False)
    assert config.sensitive is False
