from urllib.parse import urlsplit

import pytest
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Mount

from conftest import Hub
from interactive_docs.app import app
from seeding import VISIBLE_COMMENT_BOX

pytestmark = pytest.mark.ui

ERROR_STATUS_FLOOR = 400
FAVICON_PATH = "/favicon.ico"
NETWORK_IDLE = "networkidle"
HUB_THREAD_TITLE = "Prefixed Posted"
HUB_GROUP_NAME = "Prefixed Group"
POSTED_COMMENT = "Prefixed comment"
SEEDED_SECTION_TITLE = "Prefixed Section"
SEEDED_SECTION_HTML = "<p>Body</p>"
NEW_THREAD_TITLE_INPUT = "#new-doc-title"
NEW_THREAD_FORM_SUBMIT = "#new-doc-form button"
ADD_GROUP_BUTTON = "#add-group-btn"
ARCHIVE_BUTTON = ".archive-doc"
UNARCHIVE_BUTTON = ".unarchive-doc"
THREAD_LINK = "a.thread-link"
POST_METHOD = "POST"
GROUPS_ROUTE = "/api/groups"
DOCS_ROUTE = "/api/docs"
SECTION_ROUTE = "/api/section"
COMMENT_ROUTE = "/api/comment"
ARCHIVE_ROUTE = "/api/docs/archive"
UNARCHIVE_ROUTE = ARCHIVE_ROUTE
SEND_COMMENT_KEYS = "Control+Enter"
EXPECTED_POST_PATHS = [GROUPS_ROUTE, DOCS_ROUTE, ARCHIVE_ROUTE, UNARCHIVE_ROUTE, COMMENT_ROUTE]


@pytest.fixture
def doc_url(hub):
    slug = TestClient(app).post("/api/docs", json={"title": "Favicon Check"}).json()["slug"]
    return f"{hub.url}/{slug}/doc.html"


def load_and_collect_failures(page, url):
    failed_responses = []
    console_errors = []
    page.on(
        "response",
        lambda response: failed_responses.append(response.url)
        if response.status >= ERROR_STATUS_FLOOR
        else None,
    )
    page.on(
        "console",
        lambda message: console_errors.append(message.text) if message.type == "error" else None,
    )
    page.goto(url, wait_until="load")
    page.wait_for_load_state(NETWORK_IDLE)
    return failed_responses, console_errors


def test_doc_page_loads_without_failed_responses_or_console_errors(page, doc_url):
    failed_responses, console_errors = load_and_collect_failures(page, doc_url)

    assert failed_responses == []
    assert console_errors == []


def test_hub_home_loads_without_failed_responses_or_console_errors(page, hub):
    failed_responses, console_errors = load_and_collect_failures(page, hub.url)

    assert failed_responses == []
    assert console_errors == []


def test_favicon_fetched_from_page_origin_is_an_image(page, doc_url):
    page.goto(doc_url)

    result = page.evaluate(
        "async (path) => { const r = await fetch(path); return [r.status, r.headers.get('content-type')]; }",
        FAVICON_PATH,
    )

    assert result[0] == 200
    assert result[1].startswith("image/")


FAVICON_LINK_SELECTOR = "head link[rel='icon']"
FAVICON_TYPE = "image/svg+xml"
ARCHIVE_PATH = "/archive.html"


def assert_declares_resolving_favicon(page, url):
    page.goto(url, wait_until="domcontentloaded")
    link = page.locator(FAVICON_LINK_SELECTOR)

    assert link.count() == 1
    assert link.get_attribute("type") == FAVICON_TYPE
    assert link.get_attribute("href") == FAVICON_PATH
    status = page.evaluate("async (href) => (await fetch(href)).status", link.evaluate("el => el.href"))
    assert status == 200


def test_hub_home_declares_favicon_link(page, hub):
    assert_declares_resolving_favicon(page, hub.url)


def test_archive_declares_favicon_link(page, hub):
    assert_declares_resolving_favicon(page, hub.url + ARCHIVE_PATH)


def test_doc_page_declares_favicon_link(page, doc_url):
    assert_declares_resolving_favicon(page, doc_url)


PATH_PREFIX = "/hubprefix"
PREFIXED_PAGES = ["/", "/archive.html", "/{slug}/doc.html"]


@pytest.fixture
def prefixed_hub(hub):
    prefixed = Hub()
    prefixed.start(Starlette(routes=[Mount(PATH_PREFIX, app=app)]))
    yield prefixed
    prefixed.stop()


@pytest.mark.parametrize("page_path", PREFIXED_PAGES)
def test_favicon_href_follows_path_prefix(page, prefixed_hub, page_path):
    slug = TestClient(app).post("/api/docs", json={"title": "Prefixed Favicon"}).json()["slug"]
    page.goto(prefixed_hub.url + PATH_PREFIX + page_path.format(slug=slug), wait_until="domcontentloaded")

    resolved = page.locator(FAVICON_LINK_SELECTOR).evaluate("el => el.href")
    assert resolved == f"{prefixed_hub.url}{PATH_PREFIX}{FAVICON_PATH}"
    assert page.evaluate("async (href) => (await fetch(href)).status", resolved) == 200


ARCHIVED_DOC_TITLE = "Prefixed Archived"


def create_doc(title):
    return TestClient(app).post("/api/docs", json={"title": title}).json()["slug"]


@pytest.mark.parametrize("page_path", PREFIXED_PAGES)
def test_make_api_fetches_prefix_aware_pages_load_without_failed_requests(page, prefixed_hub, page_path):
    slug = create_doc("Prefixed Api Fetches")
    archived_slug = create_doc(ARCHIVED_DOC_TITLE)
    TestClient(app).post(ARCHIVE_ROUTE, json={"doc": archived_slug, "archived": True})
    failed_requests = []
    console_errors = []
    page.on(
        "response",
        lambda response: failed_requests.append(response.url)
        if response.status >= ERROR_STATUS_FLOOR
        else None,
    )
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)

    page.goto(prefixed_hub.url + PATH_PREFIX + page_path.format(slug=slug), wait_until="load")
    page.wait_for_load_state(NETWORK_IDLE)

    assert failed_requests == []
    assert console_errors == []
    assert page.evaluate("() => typeof escapeHtml") == "function"


def watch_failures_and_posts(page):
    failed_requests = []
    posted_paths = []
    page.on(
        "response",
        lambda response: failed_requests.append(response.url) if response.status >= ERROR_STATUS_FLOOR else None,
    )
    page.on(
        "request",
        lambda request: posted_paths.append(urlsplit(request.url).path) if request.method == POST_METHOD else None,
    )
    return failed_requests, posted_paths


def click_and_expect_success(page, button_selector, route):
    with page.expect_response(lambda response: response.url.endswith(PATH_PREFIX + route)) as response_info:
        page.locator(button_selector).first.click()
    assert response_info.value.status < ERROR_STATUS_FLOOR


def test_make_api_fetches_prefix_aware_posts_create_archive_and_comment_behind_prefix(page, prefixed_hub):
    slug = create_doc("Prefixed Commented")
    TestClient(app).post(
        SECTION_ROUTE, json={"doc": slug, "title": SEEDED_SECTION_TITLE, "html": SEEDED_SECTION_HTML}
    )
    failed_requests, posted_paths = watch_failures_and_posts(page)
    page.on("dialog", lambda dialog: dialog.accept(HUB_GROUP_NAME))

    page.goto(prefixed_hub.url + PATH_PREFIX + "/", wait_until="load")
    page.click(ADD_GROUP_BUTTON)
    page.fill(NEW_THREAD_TITLE_INPUT, HUB_THREAD_TITLE)
    page.click(NEW_THREAD_FORM_SUBMIT)
    page.locator(THREAD_LINK, has_text=HUB_THREAD_TITLE).wait_for()
    click_and_expect_success(page, ARCHIVE_BUTTON, ARCHIVE_ROUTE)
    page.goto(prefixed_hub.url + PATH_PREFIX + ARCHIVE_PATH, wait_until="load")
    click_and_expect_success(page, UNARCHIVE_BUTTON, UNARCHIVE_ROUTE)
    page.goto(prefixed_hub.url + PATH_PREFIX + f"/{slug}/doc.html", wait_until="load")
    page.fill(VISIBLE_COMMENT_BOX, POSTED_COMMENT)
    with page.expect_response(lambda response: response.url.endswith(COMMENT_ROUTE)):
        page.press(VISIBLE_COMMENT_BOX, SEND_COMMENT_KEYS)

    assert failed_requests == []
    assert posted_paths == [PATH_PREFIX + path for path in EXPECTED_POST_PATHS]


def test_make_api_fetches_prefix_aware_hub_lists_and_archive_lists_docs_behind_prefix(page, prefixed_hub):
    slug = create_doc("Prefixed Listed")
    archived_slug = create_doc(ARCHIVED_DOC_TITLE)
    TestClient(app).post(ARCHIVE_ROUTE, json={"doc": archived_slug, "archived": True})

    page.goto(prefixed_hub.url + PATH_PREFIX + "/", wait_until="load")
    page.wait_for_selector(f"a[data-slug='{slug}']")
    assert page.locator(f"a[data-slug='{slug}']").get_attribute("href") == f"{PATH_PREFIX}/{slug}/doc.html"

    page.goto(prefixed_hub.url + PATH_PREFIX + ARCHIVE_PATH, wait_until="load")
    page.wait_for_selector(f"a[href='{PATH_PREFIX}/{archived_slug}/doc.html']")
