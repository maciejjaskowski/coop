"""ADR 0037, widened by ADR 0040: any file type is uploaded via POST
/api/attachment and stored as a plain file under <doc>/uploads/, served back
through the existing catch-all static route -- no new static mount needed.
A trusted image extension (attachments.IMAGE_EXTENSIONS) keeps rendering
inline exactly as before; every other type is always forced to download via
Content-Disposition: attachment (ADR 0040).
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
    assert body["url"].startswith(f"{doc}/uploads/")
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


def test_post_attachment_accepts_non_image_file_type(client, doc, data_dir):
    # ADR 0040: the user explicitly asked for any file type, even html --
    # the old image-only allow-list is gone.
    response = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("notes.html", b"<script>alert(1)</script>", "text/html")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["url"].startswith(f"{doc}/uploads/")
    assert body["url"].endswith(".html")
    assert (data_dir / body["url"]).read_bytes() == b"<script>alert(1)</script>"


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


def test_uploaded_image_served_without_content_disposition(client, doc):
    # ADR 0040 carve-out: a pasted/dropped image keeps rendering inline
    # exactly as before -- no forced download for trusted image extensions.
    upload = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("photo.png", b"pixels", "image/png")},
    )
    url = upload.json()["url"]

    served = client.get(f"/{url}")
    assert served.status_code == 200
    assert "content-disposition" not in served.headers


def test_uploaded_non_image_served_with_content_disposition_attachment(client, doc):
    upload = client.post(
        "/api/attachment",
        data={"doc": doc},
        files={"file": ("notes.html", b"<script>alert(1)</script>", "text/html")},
    )
    url = upload.json()["url"]

    served = client.get(f"/{url}")
    assert served.status_code == 200
    assert served.headers["content-disposition"] == "attachment"


def test_agent_authored_attachment_not_forced_to_download(client, doc, data_dir):
    # <slug>/attachments/ is the agent's own trusted, directly-written
    # directory (same convention as state.json, never through this upload
    # endpoint) -- it must keep rendering inline exactly as before ADR 0040,
    # for every extension, unlike <slug>/uploads/.
    attachments_dir = data_dir / doc / "attachments"
    attachments_dir.mkdir(parents=True)
    (attachments_dir / "shot.png").write_bytes(b"pixels")
    (attachments_dir / "page.html").write_bytes(b"<html></html>")

    for name in ("shot.png", "page.html"):
        served = client.get(f"/{doc}/attachments/{name}")
        assert served.status_code == 200
        assert "content-disposition" not in served.headers
