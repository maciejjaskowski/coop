import pytest

from seeding import COMMENT_BOX, seed_doc

pytestmark = pytest.mark.ui

PHONE_VIEWPORT = {"width": 375, "height": 800}
SEND_LABEL = "Send"
SEND_BUTTON = f"form button:text-is('{SEND_LABEL}')"
DOC_TITLE = "Phone"
SECTION_TITLES = ["General", "Pricing", "Rollout"]


@pytest.fixture
def viewport():
    return PHONE_VIEWPORT


@pytest.fixture
def opened(page, hub):
    slug = seed_doc(DOC_TITLE, SECTION_TITLES)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for(state="attached")
    return page


def test_every_send_button_is_fully_inside_the_viewport(opened):
    edges = opened.locator(SEND_BUTTON).evaluate_all(
        "buttons => buttons.filter(b => b.offsetParent).map(b => {"
        " const r = b.getBoundingClientRect(); return [r.left, r.right]; })"
    )

    assert edges
    assert all(left >= 0 and right <= PHONE_VIEWPORT["width"] for left, right in edges)


def test_page_does_not_overflow_horizontally(opened):
    scroll_width, client_width = opened.evaluate(
        "[document.documentElement.scrollWidth, document.documentElement.clientWidth]"
    )

    assert scroll_width == client_width


def test_columns_row_does_not_scroll_horizontally(opened):
    scroll_width, client_width = opened.evaluate(
        "(() => { const row = document.getElementById('columns'); return [row.scrollWidth, row.clientWidth]; })()"
    )

    assert scroll_width == client_width


TOUCH_TARGET_PHONE_PX = 44
LAST_PHONE_WIDTH = 767
FIRST_WIDE_WIDTH = 768
DESKTOP_WIDTH = 1280
VIEWPORT_HEIGHT = 800
NO_MIN_HEIGHT = "auto"
VISIBLE_SEND_HEIGHTS = (
    "buttons => buttons.filter(b => b.offsetParent).map(b => b.getBoundingClientRect().height)"
)


def send_heights(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(SEND_BUTTON).evaluate_all(VISIBLE_SEND_HEIGHTS)


def send_min_heights(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(SEND_BUTTON).evaluate_all(
        "buttons => buttons.filter(b => b.offsetParent).map(b => getComputedStyle(b).minHeight)"
    )


def test_every_send_button_is_a_phone_touch_target(opened):
    heights = send_heights(opened, PHONE_VIEWPORT["width"])

    assert heights
    assert all(h >= TOUCH_TARGET_PHONE_PX for h in heights)


def test_send_button_is_a_touch_target_at_the_last_phone_width(opened):
    heights = send_heights(opened, LAST_PHONE_WIDTH)

    assert heights
    assert all(h >= TOUCH_TARGET_PHONE_PX for h in heights)


@pytest.mark.parametrize("width", [FIRST_WIDE_WIDTH, DESKTOP_WIDTH])
def test_send_button_has_no_touch_minimum_from_the_first_wide_width(opened, width):
    min_heights = send_min_heights(opened, width)

    assert min_heights
    assert all(h == NO_MIN_HEIGHT for h in min_heights)
