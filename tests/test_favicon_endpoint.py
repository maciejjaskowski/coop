from interactive_docs import storage

CUSTOM_MAX_AGE_SECONDS = 42


def test_favicon_returns_200_with_svg_icon(client):
    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")
    assert response.content.lstrip().startswith(b"<svg")


def test_favicon_is_not_marked_no_store_in_sensitive_mode(client, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)

    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert "no-store" not in response.headers.get("cache-control", "")


def test_favicon_is_publicly_cacheable_for_the_configured_max_age(client):
    response = client.get("/favicon.ico")

    assert response.headers["cache-control"] == f"public, max-age={storage.FAVICON.max_age_seconds}"
    assert storage.FAVICON.max_age_seconds > 0


def test_favicon_max_age_can_be_overridden_by_env(client, monkeypatch):
    monkeypatch.setenv("INTERACTIVE_DOCS_FAVICON_MAX_AGE_SECONDS", str(CUSTOM_MAX_AGE_SECONDS))
    monkeypatch.setattr(
        storage,
        "FAVICON",
        storage.load_section(storage.CODE_DIR / "config.yaml", "favicon", storage.FaviconConfig),
    )

    response = client.get("/favicon.ico")

    assert response.headers["cache-control"] == f"public, max-age={CUSTOM_MAX_AGE_SECONDS}"


def test_doc_titled_like_the_favicon_route_gets_a_non_colliding_slug(client):
    ico = client.post("/api/docs", json={"title": "favicon.ico"}).json()["slug"]
    plain = client.post("/api/docs", json={"title": "favicon"}).json()["slug"]

    assert ico == "favicon-ico"
    assert plain == "favicon"
    assert client.get("/favicon.ico").headers["content-type"].startswith("image/svg+xml")
