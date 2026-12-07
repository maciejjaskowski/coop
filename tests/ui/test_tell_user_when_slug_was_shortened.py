import pytest

pytestmark = pytest.mark.ui

OVERLONG_TITLE_LENGTH = 300
NOTICE = "#new-doc-notice"
NOTICE_TIMEOUT_MS = 5000
SETTLE_MS = 500
FAILED_CREATE_STATUS = 400
PHONE_VIEWPORT = {"width": 375, "height": 800}


def create_from_form(page, hub, title):
    page.goto(f"{hub.url}/")
    page.fill("#new-doc-title", title)
    page.press("#new-doc-title", "Enter")


def test_overlong_title_shows_shortened_slug_notice(hub, page):
    create_from_form(page, hub, "a" * OVERLONG_TITLE_LENGTH)

    page.wait_for_selector(f"{NOTICE}:not(.hidden)", timeout=NOTICE_TIMEOUT_MS)
    assert "shortened" in page.inner_text(NOTICE).lower()


def test_short_title_shows_no_notice(hub, page):
    create_from_form(page, hub, "Short title")

    page.wait_for_selector("[data-thread-card]", timeout=NOTICE_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    assert page.locator(f"{NOTICE}:not(.hidden)").count() == 0


def test_notice_hides_on_the_next_fitting_title(hub, page):
    create_from_form(page, hub, "a" * OVERLONG_TITLE_LENGTH)
    page.wait_for_selector(f"{NOTICE}:not(.hidden)", timeout=NOTICE_TIMEOUT_MS)

    page.fill("#new-doc-title", "Short title")
    page.press("#new-doc-title", "Enter")

    page.wait_for_selector(f"{NOTICE}.hidden", state="attached", timeout=NOTICE_TIMEOUT_MS)


def test_notice_is_a_polite_status_region(hub, page):
    page.goto(f"{hub.url}/")

    assert page.get_attribute(NOTICE, "role") == "status"


def test_long_single_word_slug_does_not_overflow_the_notice(hub, browser):
    narrow_page = browser.new_page(viewport=PHONE_VIEWPORT)
    create_from_form(narrow_page, hub, "a" * OVERLONG_TITLE_LENGTH)
    narrow_page.wait_for_selector(f"{NOTICE}:not(.hidden)", timeout=NOTICE_TIMEOUT_MS)

    sizes = narrow_page.eval_on_selector(NOTICE, "el => [el.scrollWidth, el.clientWidth]")

    assert sizes[0] <= sizes[1]


def test_failed_create_hides_the_previous_notice(hub, page):
    create_from_form(page, hub, "a" * OVERLONG_TITLE_LENGTH)
    page.wait_for_selector(f"{NOTICE}:not(.hidden)", timeout=NOTICE_TIMEOUT_MS)
    page.route(
        "**/api/docs",
        lambda route: route.fulfill(
            status=FAILED_CREATE_STATUS,
            content_type="application/json",
            body='{"error": "rejected"}',
        )
        if route.request.method == "POST"
        else route.continue_(),
    )

    page.fill("#new-doc-title", "Another title")
    page.press("#new-doc-title", "Enter")

    page.wait_for_selector("#new-doc-error:not(.hidden)", timeout=NOTICE_TIMEOUT_MS)
    assert page.locator(f"{NOTICE}.hidden").count() == 1
