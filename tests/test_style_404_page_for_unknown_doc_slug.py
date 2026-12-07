import pytest

from interactive_docs.routes_docs import NOT_FOUND_STATUS_CODE

DOC_LIST_LINK = '<a href="/"'
UNKNOWN_SLUG = "no-such-doc"
INVALID_SLUGS = ["Legacy_Doc", "UPPER", "a.b"]
HTML_CONTENT_TYPE = "text/html"
HOSTILE_SLUG = "%3Cscript%3Ex"
HOSTILE_SLUG_DECODED = "<script>x"
HOSTILE_SLUG_ESCAPED = "&lt;script&gt;x"


def test_unknown_slug_returns_html_404_with_link_to_doc_list(client):
    response = client.get(f"/{UNKNOWN_SLUG}/doc.html")
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(HTML_CONTENT_TYPE)
    assert DOC_LIST_LINK in response.text


@pytest.mark.parametrize("slug", INVALID_SLUGS)
def test_invalid_slug_returns_html_404_with_link_to_doc_list(client, slug):
    response = client.get(f"/{slug}/doc.html")
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.headers["content-type"].startswith(HTML_CONTENT_TYPE)
    assert DOC_LIST_LINK in response.text


def test_requested_slug_is_not_reflected_in_page(client):
    response = client.get(f"/{HOSTILE_SLUG}/doc.html")
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert HOSTILE_SLUG_DECODED not in response.text
    assert HOSTILE_SLUG_ESCAPED not in response.text


def test_api_routes_keep_json_error(client):
    response = client.get(f"/api/state?doc={UNKNOWN_SLUG}")
    assert response.status_code == NOT_FOUND_STATUS_CODE
    assert response.json()["error"]
