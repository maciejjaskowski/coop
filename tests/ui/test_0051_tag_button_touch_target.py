"""ADR 0051 and Touch target principle: the +tag button is a phone touch target and keeps its desktop size."""

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TOUCH_TARGET_PHONE_PX = 44
LAST_PHONE_WIDTH = 767
FIRST_WIDE_WIDTH = 768
PHONE_WIDTH = 375
DESKTOP_WIDTH = 1280
VIEWPORT_HEIGHT = 800
NO_MIN_SIZE = "0px"
TAG_EDITOR_TOGGLE = "button:text-is('+tag')"
VISIBLE_BOXES = (
    "buttons => buttons.filter(b => b.offsetParent).map(b => {"
    " const r = b.getBoundingClientRect(); return [r.width, r.height]; })"
)
VISIBLE_MIN_SIZES = (
    "buttons => buttons.filter(b => b.offsetParent).map(b => {"
    " const s = getComputedStyle(b); return [s.minWidth, s.minHeight]; })"
)


@pytest.fixture
def opened(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def tag_button_boxes(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(TAG_EDITOR_TOGGLE).evaluate_all(VISIBLE_BOXES)


def tag_button_min_sizes(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(TAG_EDITOR_TOGGLE).evaluate_all(VISIBLE_MIN_SIZES)


@pytest.mark.parametrize("width", [PHONE_WIDTH, LAST_PHONE_WIDTH])
def test_every_tag_button_is_a_phone_touch_target(opened, width):
    boxes = tag_button_boxes(opened, width)

    assert boxes
    assert all(w >= TOUCH_TARGET_PHONE_PX and h >= TOUCH_TARGET_PHONE_PX for w, h in boxes)


@pytest.mark.parametrize("width", [FIRST_WIDE_WIDTH, DESKTOP_WIDTH])
def test_tag_button_has_no_touch_minimum_from_the_first_wide_width(opened, width):
    min_sizes = tag_button_min_sizes(opened, width)

    assert min_sizes
    assert all(size == NO_MIN_SIZE for pair in min_sizes for size in pair)
