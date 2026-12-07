import re

from interactive_docs import storage

SHARED_SCRIPT_URL = "/_template/escape-html.js"
LOADER_CALL = re.compile(r"loadSharedScripts\((\[[^\]]*\])\)\.then\(runPageMainScript\)")
ESCAPE_HTML_DEFINITION = re.compile(r"function\s+escapeHtml\s*\(")
PAGES_USING_ESCAPE_HTML = (
    storage.CODE_DIR / "index.html",
    storage.CODE_DIR / "archive.html",
    storage.TEMPLATE_DIR / "doc.html",
)


def test_shared_script_is_served(client):
    response = client.get(SHARED_SCRIPT_URL)
    assert response.status_code == 200
    assert ESCAPE_HTML_DEFINITION.search(response.text)


def test_only_the_shared_script_defines_escape_html():
    definers = [
        page.name
        for page in PAGES_USING_ESCAPE_HTML
        if ESCAPE_HTML_DEFINITION.search(page.read_text(encoding="utf-8"))
    ]
    assert definers == []


def test_each_page_loads_the_shared_script():
    for page in PAGES_USING_ESCAPE_HTML:
        call = LOADER_CALL.search(page.read_text(encoding="utf-8"))
        assert call is not None, page.name
        assert f'"{SHARED_SCRIPT_URL}"' in call.group(1), page.name


def test_doc_page_served_by_hub_loads_the_shared_script(client, doc):
    assert SHARED_SCRIPT_URL in client.get(f"/{doc}/doc.html").text
