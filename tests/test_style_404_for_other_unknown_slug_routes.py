import pytest

from interactive_docs.routes_docs import NOT_FOUND_STATUS_CODE

DOC_LIST_LINK = '<a href="/"'
UNKNOWN_SLUG = "no-such-doc"
HTML_CONTENT_TYPE = "text/html"
JSON_CONTENT_TYPE = "application/json"
BROWSER_ACCEPT = {"Accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
UNKNOWN_SLUG_PATHS = [
    f"/{UNKNOWN_SLUG}/",
    f"/{UNKNOWN_SLUG}",
    f"/{UNKNOWN_SLUG}/state.json",
    f"/{UNKNOWN_SLUG}/doc.html/",
]


@pytest.mark.parametrize("path", UNKNOWN_SLUG_PATHS)
def test_browser_gets_html_404_with_link_to_doc_list(client, path):
    response = client.get(path, headers=BROWSER_ACCEPT)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(HTML_CONTENT_TYPE)
    assert DOC_LIST_LINK in response.text


@pytest.mark.parametrize("path", UNKNOWN_SLUG_PATHS)
def test_non_browser_request_keeps_json_error(client, path):
    response = client.get(path)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(JSON_CONTENT_TYPE)
    assert response.json()["error"]


def test_unknown_api_path_keeps_json_error_for_browser(client):
    response = client.get("/api/no-such-route", headers=BROWSER_ACCEPT)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(JSON_CONTENT_TYPE)


API_PATHS = ["/api", "/api/x", "/api/no-such-route"]
ACCEPT_HEADERS = [
    BROWSER_ACCEPT["Accept"],
    "TEXT/HTML",
    "text/html;q=0",
    "application/json",
]
UPPERCASE_HTML_ACCEPT = {"Accept": "TEXT/HTML"}
REFUSED_HTML_ACCEPT = {"Accept": "text/html;q=0"}
MISSING_ASSET = "missing.png"


@pytest.mark.parametrize("path", API_PATHS)
@pytest.mark.parametrize("accept", ACCEPT_HEADERS)
def test_api_paths_return_json_for_every_accept(client, path, accept):
    response = client.get(path, headers={"Accept": accept})
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(JSON_CONTENT_TYPE)
    assert response.json()["error"]


def test_uppercase_html_accept_gets_html_404(client):
    response = client.get(f"/{UNKNOWN_SLUG}/", headers=UPPERCASE_HTML_ACCEPT)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(HTML_CONTENT_TYPE)
    assert DOC_LIST_LINK in response.text


def test_html_accept_with_zero_quality_gets_json_404(client):
    response = client.get(f"/{UNKNOWN_SLUG}/", headers=REFUSED_HTML_ACCEPT)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(JSON_CONTENT_TYPE)
    assert response.json()["error"]


def test_missing_asset_of_valid_doc_gets_html_404_for_browser(client, doc):
    response = client.get(f"/{doc}/{MISSING_ASSET}", headers=BROWSER_ACCEPT)
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(HTML_CONTENT_TYPE)
    assert DOC_LIST_LINK in response.text


def test_missing_asset_of_valid_doc_gets_json_404_without_html_accept(client, doc):
    response = client.get(f"/{doc}/{MISSING_ASSET}")
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(JSON_CONTENT_TYPE)
    assert response.json()["error"]
