"""ADR 0051: a very long thread title stays inside the viewport on the doc page and in the doc list."""

import pytest

from seeding import seed_doc

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
LONG_TITLE_LENGTH = 80
WIDE_TITLE_LENGTH = 120
PHONE_WIDTH = 375
LAPTOP_WIDTH = 1280
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 900
WIDTHS = [PHONE_WIDTH, LAPTOP_WIDTH, DESKTOP_WIDTH]
SUBPIXEL_TOLERANCE_PX = 1
PAGE_OVERFLOW_SCRIPT = "document.documentElement.scrollWidth - window.innerWidth"
RIGHT_EDGE_SCRIPT = "el => el.getBoundingClientRect().right"
TITLE_LINK = "[data-thread-card] a.thread-link"
TITLE_TEXT = "[data-thread-card] [data-thread-title]"
SLUG_TEXT = "[data-thread-card] [data-thread-slug]"
HEADING = "header h1"
LANGUAGE_SWITCHER = "#language-switcher"
SEARCH_BOX = "#thread-search-input"
ELLIPSIS_SCRIPT = "el => getComputedStyle(el).textOverflow"


def long_title(length):
    return "W" * length


def seed_long_titled_doc(length):
    return seed_doc(long_title(length), [])


def assert_no_sideways_scroll(page):
    assert page.evaluate(PAGE_OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX


@pytest.mark.parametrize("width", WIDTHS)
def test_doc_page_with_unbroken_title_does_not_scroll_sideways(hub, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    slug = seed_long_titled_doc(WIDE_TITLE_LENGTH)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(HEADING, timeout=RENDER_TIMEOUT_MS)
    page.wait_for_selector(LANGUAGE_SWITCHER, timeout=RENDER_TIMEOUT_MS)
    assert_no_sideways_scroll(page)
    for selector in (LANGUAGE_SWITCHER, SEARCH_BOX):
        assert page.locator(selector).evaluate(RIGHT_EDGE_SCRIPT) <= width + SUBPIXEL_TOLERANCE_PX


@pytest.mark.parametrize("width", WIDTHS)
def test_doc_list_with_unbroken_title_does_not_scroll_sideways(hub, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    seed_long_titled_doc(LONG_TITLE_LENGTH)
    page.goto(f"{hub.url}/")
    page.wait_for_selector(TITLE_LINK, timeout=RENDER_TIMEOUT_MS)
    assert_no_sideways_scroll(page)


def test_doc_list_with_short_title_does_not_scroll_sideways_at_phone_width(hub, page):
    page.set_viewport_size({"width": PHONE_WIDTH, "height": VIEWPORT_HEIGHT})
    seed_doc("Short", [])
    page.goto(f"{hub.url}/")
    page.wait_for_selector(TITLE_LINK, timeout=RENDER_TIMEOUT_MS)
    assert_no_sideways_scroll(page)


def test_doc_list_truncates_title_and_slug_and_keeps_full_text_in_title_attribute(hub, page):
    page.set_viewport_size({"width": PHONE_WIDTH, "height": VIEWPORT_HEIGHT})
    title = long_title(LONG_TITLE_LENGTH)
    slug = seed_doc(title, [])
    page.goto(f"{hub.url}/")
    page.wait_for_selector(TITLE_LINK, timeout=RENDER_TIMEOUT_MS)
    title_element = page.locator(TITLE_TEXT)
    slug_element = page.locator(SLUG_TEXT)
    assert title_element.get_attribute("title") == title
    assert slug_element.get_attribute("title") == f"/{slug}/"
    assert title_element.evaluate(ELLIPSIS_SCRIPT) == "ellipsis"
    assert slug_element.evaluate(ELLIPSIS_SCRIPT) == "ellipsis"
