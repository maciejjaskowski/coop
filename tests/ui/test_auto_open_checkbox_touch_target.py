import pytest
from seeding import COMMENT_BOX, seed_doc

pytestmark = pytest.mark.ui

PHONE_VIEWPORT = {"width": 375, "height": 800}
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
TOUCH_TARGET_PHONE_PX = 44
SUBPIXEL_TOLERANCE_PX = 1
DESKTOP_LABEL_HEIGHT_PX = 24
CHECKBOX_ID = "auto-open-on-reply"
LABEL_ID = "auto-open-on-reply-label"
DOC_TITLE = "Auto open"
SECTION_TITLE = "General"
BOX_OF = "e => { const r = e.getBoundingClientRect(); return [r.width, r.height]; }"


@pytest.fixture
def viewport():
    return PHONE_VIEWPORT


@pytest.fixture
def opened(page, hub):
    slug = seed_doc(DOC_TITLE, [SECTION_TITLE])
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for(state="attached")
    return page


def label_box(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(f"#{LABEL_ID}").evaluate(BOX_OF)


@pytest.mark.parametrize("width", [PHONE_VIEWPORT["width"], TABLET_WIDTH - 1])
def test_label_and_checkbox_form_a_phone_touch_target(opened, width):
    box_width, box_height = label_box(opened, width)

    assert box_width >= TOUCH_TARGET_PHONE_PX
    assert box_height >= TOUCH_TARGET_PHONE_PX


def test_clicking_the_label_edge_toggles_the_checkbox_at_phone_width(opened):
    opened.set_viewport_size(PHONE_VIEWPORT)
    label = opened.locator(f"#{LABEL_ID}")
    box = label.bounding_box()

    opened.mouse.click(box["x"] + box["width"] - 1, box["y"] + box["height"] - 1)

    assert opened.locator(f"#{CHECKBOX_ID}").is_checked()


@pytest.mark.parametrize("width", [TABLET_WIDTH, DESKTOP_WIDTH])
def test_label_keeps_its_height_from_the_first_wide_width(opened, width):
    _, box_height = label_box(opened, width)

    assert box_height < TOUCH_TARGET_PHONE_PX
    assert abs(box_height - DESKTOP_LABEL_HEIGHT_PX) < SUBPIXEL_TOLERANCE_PX


def test_page_does_not_overflow_horizontally_at_phone_width(opened):
    opened.set_viewport_size(PHONE_VIEWPORT)
    scroll_width, client_width = opened.evaluate(
        "[document.documentElement.scrollWidth, document.documentElement.clientWidth]"
    )

    assert scroll_width == client_width
