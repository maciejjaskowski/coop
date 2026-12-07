"""ADR 0054 and Touch target principle: the page header search box is a phone touch target and keeps its desktop size."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TOUCH_TARGET_PHONE_PX = 44
LAST_PHONE_WIDTH = 767
FIRST_WIDE_WIDTH = 768
PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1280
WIDE_DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
NO_MIN_SIZE = "0px"
SEARCH_BOX = "#thread-search-input"
SCREENSHOT_WIDTHS = (PHONE_WIDTH, TABLET_WIDTH, WIDE_DESKTOP_WIDTH)
SCREENSHOT_DIR = os.environ.get("SEARCH_BOX_SHOTS_DIR")
BOX_HEIGHT = "box => box.getBoundingClientRect().height"
BOX_MIN_HEIGHT = "box => getComputedStyle(box).minHeight"
BOX_FITS_VIEWPORT = "box => box.getBoundingClientRect().right <= document.documentElement.clientWidth"


@pytest.fixture
def opened(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Search"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(SEARCH_BOX, timeout=RENDER_TIMEOUT_MS)
    return page


def at_width(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(SEARCH_BOX)


@pytest.mark.parametrize("width", [PHONE_WIDTH, LAST_PHONE_WIDTH])
def test_search_box_is_a_phone_touch_target(opened, width):
    assert at_width(opened, width).evaluate(BOX_HEIGHT) >= TOUCH_TARGET_PHONE_PX


@pytest.mark.parametrize("width", [FIRST_WIDE_WIDTH, DESKTOP_WIDTH])
def test_search_box_has_no_touch_minimum_from_the_first_wide_width(opened, width):
    box = at_width(opened, width)

    assert box.evaluate(BOX_MIN_HEIGHT) == NO_MIN_SIZE
    assert box.evaluate(BOX_HEIGHT) < TOUCH_TARGET_PHONE_PX


def test_search_box_stays_inside_the_phone_viewport(opened):
    assert at_width(opened, PHONE_WIDTH).evaluate(BOX_FITS_VIEWPORT)


@pytest.mark.skipif(not SCREENSHOT_DIR, reason="SEARCH_BOX_SHOTS_DIR not set")
@pytest.mark.parametrize("width", SCREENSHOT_WIDTHS)
def test_screenshot_search_box(opened, width):
    at_width(opened, width)
    Path(SCREENSHOT_DIR).mkdir(parents=True, exist_ok=True)
    opened.screenshot(path=str(Path(SCREENSHOT_DIR) / f"after-{width}.png"))
