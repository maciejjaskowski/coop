import pytest
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Mount

from conftest import Hub
from interactive_docs.app import app

pytestmark = pytest.mark.ui

PATH_PREFIX = "/hubprefix"
PAGE_PATHS = ["/", "/archive.html", "/{slug}/doc.html"]
FAILED_RESPONSE_FLOOR = 400
SHARED_SCRIPT_ROUTE_MARKER = "/_template/"
RECORD_DOCUMENT_WRITE_JS = """
window.documentWriteCalls = [];
const originalWrite = document.write.bind(document);
document.write = (...chunks) => { window.documentWriteCalls.push(chunks.join("")); originalWrite(...chunks); };
"""
SHARED_SCRIPT_SOURCES_JS = (
    "() => [...document.scripts].map(s => s.src).filter(src => src.includes('%s')).map(src => new URL(src).pathname)"
    % SHARED_SCRIPT_ROUTE_MARKER
)
EXPECTED_SHARED_ORDER = {
    "/": ["/_template/page-messages.js", "/_template/escape-html.js", "/_template/sensitive-memory-store-name.js"],
    "/archive.html": ["/_template/page-messages.js", "/_template/escape-html.js"],
    "/{slug}/doc.html": ["/_template/vendor/purify.min.js", "/_template/escape-html.js", "/_template/sensitive-memory-store-name.js"],
}
SETTLED_FRAMES_JS = "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"


@pytest.fixture
def prefixed_hub(hub):
    prefixed = Hub()
    prefixed.start(Starlette(routes=[Mount(PATH_PREFIX, app=app)]))
    yield prefixed
    prefixed.stop()


@pytest.mark.parametrize("page_path", PAGE_PATHS)
def test_shared_scripts_load_in_order_behind_a_prefix_without_document_write(page, prefixed_hub, page_path):
    slug = TestClient(app).post("/api/docs", json={"title": "Script Loading"}).json()["slug"]
    failed_responses = []
    console_errors = []
    page.on(
        "response",
        lambda response: failed_responses.append(response.url) if response.status >= FAILED_RESPONSE_FLOOR else None,
    )
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
    page.add_init_script(RECORD_DOCUMENT_WRITE_JS)

    page.goto(prefixed_hub.url + PATH_PREFIX + page_path.format(slug=slug), wait_until="load")
    page.evaluate(SETTLED_FRAMES_JS)

    expected = [PATH_PREFIX + route for route in EXPECTED_SHARED_ORDER[page_path]]
    assert page.evaluate(SHARED_SCRIPT_SOURCES_JS) == expected
    assert page.evaluate("() => window.documentWriteCalls") == []
    assert page.evaluate("() => typeof escapeHtml") == "function"
    assert failed_responses == []
    assert console_errors == []


def test_hub_main_script_runs_after_the_shared_scripts(page, prefixed_hub):
    page.goto(prefixed_hub.url + PATH_PREFIX + "/", wait_until="load")
    page.evaluate(SETTLED_FRAMES_JS)

    assert page.locator("h1").inner_text() != ""
    assert page.evaluate("() => typeof applyPageMessages") == "function"
