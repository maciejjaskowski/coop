from urllib.parse import urlsplit

import pytest
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Mount

from conftest import LOOPBACK_HOST, Hub
from interactive_docs.app import app

pytestmark = pytest.mark.ui

MARKUP_PREFIX = '/"><img src=x onerror=alert(1)>'
FOREIGN_HOST = "evil.example"
TAILWIND_CDN_HOST = "cdn.tailwindcss.com"
JSDELIVR_CDN_HOST = "cdn.jsdelivr.net"
ALLOWED_HOSTS = {LOOPBACK_HOST, TAILWIND_CDN_HOST, JSDELIVR_CDN_HOST}
FOREIGN_PREFIX = f"/{FOREIGN_HOST}/x"
DOUBLE_SLASH_PREFIX = f"/{FOREIGN_PREFIX}"
ENCODED_MARKUP_PREFIX = "/%22%3E%3Cimg%20src=x%20onerror=alert(1)%3E"
BARE_DOUBLE_SLASH_URL_PREFIX = "//"
TRIPLE_SLASH_URL_PREFIX = "///a"
TRIPLE_SLASH_MOUNT = "/a"
COLLAPSED_PATH_PREFIXES = [
    ("", BARE_DOUBLE_SLASH_URL_PREFIX, ""),
    (TRIPLE_SLASH_MOUNT, TRIPLE_SLASH_URL_PREFIX, TRIPLE_SLASH_MOUNT),
]
INJECTED_IMAGE_SELECTOR = "img[src='x']"
PAGE_PATHS = ["/", "/archive.html", "/{slug}/doc.html"]
SETTLED_FRAMES_JS = "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"


class CollapsingProxy:
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            scope = {**scope, "path": "/" + scope["path"].lstrip("/")}
        await self.inner(scope, receive, send)


def serve_prefixed(prefix, wrap=lambda served: served):
    hub = Hub()
    hub.start(wrap(Starlette(routes=[Mount(prefix, app=app)])))
    return hub


def collapsed_url_path(mount, url_prefix, page_path, slug):
    page_path_after_prefix = page_path if mount else page_path.lstrip("/")
    return (url_prefix + page_path_after_prefix).format(slug=slug)


def create_doc(title):
    return TestClient(app).post("/api/docs", json={"title": title}).json()["slug"]


def watch_requests(page):
    requested_hosts = []
    dialogs = []
    page.on("request", lambda request: requested_hosts.append(urlsplit(request.url).hostname))
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
    return requested_hosts, dialogs


@pytest.fixture
def collapsing_prefixed_hub_factory(hub):
    started = []

    def start(mount):
        prefixed = serve_prefixed(mount, CollapsingProxy)
        started.append(prefixed)
        return prefixed

    yield start
    for prefixed in started:
        prefixed.stop()


@pytest.fixture
def markup_prefixed_hub(hub):
    prefixed = serve_prefixed(MARKUP_PREFIX)
    yield prefixed
    prefixed.stop()


@pytest.fixture
def double_slash_hub(hub):
    prefixed = serve_prefixed(FOREIGN_PREFIX, CollapsingProxy)
    yield prefixed
    prefixed.stop()


@pytest.mark.parametrize("page_path", PAGE_PATHS)
def test_markup_prefix_injects_no_element_and_no_dialog(page, markup_prefixed_hub, page_path):
    slug = create_doc("Hostile Markup Prefix")
    _, dialogs = watch_requests(page)

    page.goto(markup_prefixed_hub.url + MARKUP_PREFIX + page_path.format(slug=slug), wait_until="load")
    page.evaluate(SETTLED_FRAMES_JS)

    assert page.locator(INJECTED_IMAGE_SELECTOR).count() == 0
    assert dialogs == []
    assert page.evaluate("() => PATH_PREFIX") == ENCODED_MARKUP_PREFIX
    assert page.evaluate("() => typeof escapeHtml") == "function"


@pytest.mark.parametrize("page_path", PAGE_PATHS)
def test_double_slash_page_path_sends_no_request_to_another_origin(page, double_slash_hub, page_path):
    slug = create_doc("Hostile Double Slash Prefix")
    requested_hosts, dialogs = watch_requests(page)

    page.goto(double_slash_hub.url + DOUBLE_SLASH_PREFIX + page_path.format(slug=slug), wait_until="load")
    page.evaluate(SETTLED_FRAMES_JS)

    assert FOREIGN_HOST not in requested_hosts
    assert dialogs == []
    assert page.evaluate("() => PATH_PREFIX") == FOREIGN_PREFIX
    assert page.evaluate("() => typeof escapeHtml") == "function"


@pytest.mark.parametrize("page_path", PAGE_PATHS)
@pytest.mark.parametrize(("mount", "url_prefix", "expected_prefix"), COLLAPSED_PATH_PREFIXES)
def test_bare_and_triple_slash_page_path_collapses_prefix_and_stays_on_origin(
    page, collapsing_prefixed_hub_factory, page_path, mount, url_prefix, expected_prefix
):
    prefixed = collapsing_prefixed_hub_factory(mount)
    slug = create_doc("Hostile Leading Slashes")
    requested_hosts, dialogs = watch_requests(page)

    page.goto(prefixed.url + collapsed_url_path(mount, url_prefix, page_path, slug), wait_until="load")
    page.evaluate(SETTLED_FRAMES_JS)

    assert page.evaluate("() => PATH_PREFIX") == expected_prefix
    assert not page.evaluate("() => PATH_PREFIX.startsWith('//')")
    assert set(requested_hosts) <= ALLOWED_HOSTS
    assert dialogs == []
    assert page.evaluate("() => typeof escapeHtml") == "function"
