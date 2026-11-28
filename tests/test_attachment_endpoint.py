"""ADR 0037: image attachments are uploaded via POST /api/attachment and
stored as plain files under <doc>/attachments/, served back through the
existing catch-all static route -- no new static mount needed.
"""

from interactive_docs import attachments


def test_post_attachment_saves_file_and_returns_relative_url(client, doc, data_dir):
    response = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("screenshot.png", b"\x89PNG fake bytes", "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["url"].startswith(f"{doc}/attachments/")
    assert body["url"].endswith(".png")

    saved = data_dir / body["url"]
    assert saved.read_bytes() == b"\x89PNG fake bytes"


def test_post_attachment_served_back_via_catch_all_static_route(client, doc, data_dir):
    upload = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("x.png", b"pixels", "image/png")},
    )
    url = upload.json()["url"]

    served = client.get(f"/{url}")
    assert served.status_code == 200
    assert served.content == b"pixels"


def test_post_attachment_generates_distinct_filenames_for_same_original_name(client, doc):
    first = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("same.png", b"one", "image/png")},
    ).json()["url"]
    second = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("same.png", b"two", "image/png")},
    ).json()["url"]
    assert first != second


def test_post_attachment_rejects_non_image_content_type(client, doc):
    response = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("x.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 415
    assert response.json() == {"error": "only image uploads are supported"}


def test_post_attachment_rejects_oversized_upload(client, doc, monkeypatch):
    # Lowers the cap rather than generating a real ~50MB body -- keeps this
    # test within the <0.1s budget (agents/TESTING.md) while still exercising
    # the real over-cap code path in attachments.save_attachment.
    monkeypatch.setattr(attachments, "MAX_ATTACHMENT_BYTES", 10)
    response = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("big.png", b"x" * 11, "image/png")},
    )
    assert response.status_code == 413
    assert response.json() == {"error": "file too large (max 50MB)"}


def test_post_attachment_missing_doc_400s(client):
    response = client.post(
        "/api/attachment", files={"file": ("x.png", b"data", "image/png")}
    )
    assert response.status_code == 400
    assert response.json() == {"error": "doc is required"}


def test_post_attachment_missing_file_400s(client, doc):
    response = client.post("/api/attachment", data={"doc": doc})
    assert response.status_code == 400
    assert response.json() == {"error": "file is required"}


def test_post_attachment_unknown_doc_404s(client):
    response = client.post(
        "/api/attachment",
        data={"doc": "does-not-exist"},
        files={"file": ("x.png", b"data", "image/png")},
    )
    assert response.status_code == 404
    assert response.json() == {"error": "unknown doc"}
