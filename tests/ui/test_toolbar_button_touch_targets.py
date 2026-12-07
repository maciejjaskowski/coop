import pytest

from seeding import COMMENT_BOX, seed_doc

pytestmark = pytest.mark.ui

PHONE_VIEWPORT = {"width": 375, "height": 800}
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
TOUCH_TARGET_PHONE_PX = 44
SUBPIXEL_TOLERANCE_PX = 1
DESKTOP_TOOLBAR_HEIGHT_PX = 26
TOOLBAR_BUTTONS = ("add-column-left", "add-column-right", "collapse-all", "expand-all", "hide-outdated")
DOC_TITLE = "Toolbar"
SECTION_TITLES = ["General", "Pricing", "Rollout"]
BOX_OF = "e => { const r = e.getBoundingClientRect(); return [r.width, r.height]; }"


@pytest.fixture
def viewport():
    return PHONE_VIEWPORT


@pytest.fixture
def opened(page, hub):
    slug = seed_doc(DOC_TITLE, SECTION_TITLES)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for(state="attached")
    return page


def box(page, button_id, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(f"#{button_id}").evaluate(BOX_OF)


@pytest.mark.parametrize("button_id", TOOLBAR_BUTTONS)
def test_toolbar_button_is_a_phone_touch_target(opened, button_id):
    width, height = box(opened, button_id, PHONE_VIEWPORT["width"])

    assert width >= TOUCH_TARGET_PHONE_PX
    assert height >= TOUCH_TARGET_PHONE_PX


@pytest.mark.parametrize("button_id", TOOLBAR_BUTTONS)
def test_toolbar_button_is_a_touch_target_at_the_last_phone_width(opened, button_id):
    width, height = box(opened, button_id, TABLET_WIDTH - 1)

    assert width >= TOUCH_TARGET_PHONE_PX
    assert height >= TOUCH_TARGET_PHONE_PX


@pytest.mark.parametrize("width", [TABLET_WIDTH, DESKTOP_WIDTH])
@pytest.mark.parametrize("button_id", TOOLBAR_BUTTONS)
def test_toolbar_button_keeps_its_height_from_the_first_wide_width(opened, button_id, width):
    _, height = box(opened, button_id, width)

    assert abs(height - DESKTOP_TOOLBAR_HEIGHT_PX) < SUBPIXEL_TOLERANCE_PX


def test_page_does_not_overflow_horizontally_at_phone_width(opened):
    opened.set_viewport_size(PHONE_VIEWPORT)
    scroll_width, client_width = opened.evaluate(
        "[document.documentElement.scrollWidth, document.documentElement.clientWidth]"
    )

    assert scroll_width == client_width
