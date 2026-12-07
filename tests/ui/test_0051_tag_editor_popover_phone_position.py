"""ADR 0051 and Touch target principle: at phone width the tag editor popover sits next to its +tag button, inside the viewport."""

import pytest
from seeding import seed_doc

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
PHONE_WIDTH = 375
PHONE_HEIGHT = 667
VIEWPORT_MARGIN_PX = 8
SUBPIXEL_TOLERANCE_PX = 1
SECTION_COUNT = 8
FILLER_PARAGRAPH_COUNT = 12
TAG_EDITOR_TOGGLE = "button:text-is('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
BOX_SCRIPT = "el => { const r = el.getBoundingClientRect(); return {top: r.top, bottom: r.bottom, left: r.left, right: r.right}; }"
SCROLL_TO_CENTRE = "el => el.scrollIntoView({block: 'center'})"
SCROLL_BY = "pixels => window.scrollBy(0, pixels)"
SCROLL_STEP_PX = 120
SCROLL_UNDER_BAR = "el => window.scrollBy(0, el.getBoundingClientRect().top + 20)"
THREAD_BAR = "#thread-bar"
NEXT_FRAME = "() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"


def long_section(title):
    return "".join(f"<p>{title} paragraph {n}</p>" for n in range(FILLER_PARAGRAPH_COUNT))


@pytest.fixture
def phone_page(hub, page):
    page.set_viewport_size({"width": PHONE_WIDTH, "height": PHONE_HEIGHT})
    slug = seed_doc("Tags", [f"Section {n}" for n in range(SECTION_COUNT)], long_section)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def open_editor_of_toggle(page, index):
    toggle = page.locator(TAG_EDITOR_TOGGLE).nth(index)
    toggle.evaluate(SCROLL_TO_CENTRE)
    toggle.click()
    editor = page.locator(TAG_EDITOR).nth(index)
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    return toggle, editor


def assert_inside_viewport(box):
    assert box["left"] >= VIEWPORT_MARGIN_PX - SUBPIXEL_TOLERANCE_PX
    assert box["right"] <= PHONE_WIDTH - VIEWPORT_MARGIN_PX + SUBPIXEL_TOLERANCE_PX
    assert box["top"] >= VIEWPORT_MARGIN_PX - SUBPIXEL_TOLERANCE_PX
    assert box["bottom"] <= PHONE_HEIGHT - VIEWPORT_MARGIN_PX + SUBPIXEL_TOLERANCE_PX


def assert_beside_without_covering(editor_box, toggle_box):
    covers = editor_box["top"] < toggle_box["bottom"] and editor_box["bottom"] > toggle_box["top"]
    assert not covers
    gap = min(abs(editor_box["top"] - toggle_box["bottom"]), abs(toggle_box["top"] - editor_box["bottom"]))
    assert gap <= VIEWPORT_MARGIN_PX


@pytest.mark.parametrize("index", [0, 3, SECTION_COUNT - 1])
def test_phone_tag_editor_is_inside_the_viewport_and_next_to_its_button(phone_page, index):
    toggle, editor = open_editor_of_toggle(phone_page, index)

    editor_box = editor.evaluate(BOX_SCRIPT)
    assert_inside_viewport(editor_box)
    assert_beside_without_covering(editor_box, toggle.evaluate(BOX_SCRIPT))


def test_phone_tag_editor_follows_its_button_when_the_page_scrolls(phone_page):
    toggle, editor = open_editor_of_toggle(phone_page, 2)

    phone_page.evaluate(SCROLL_BY, SCROLL_STEP_PX)

    assert_beside_without_covering(editor.evaluate(BOX_SCRIPT), toggle.evaluate(BOX_SCRIPT))


def test_phone_tag_editor_stays_below_the_sticky_thread_bar(phone_page):
    toggle = phone_page.locator(TAG_EDITOR_TOGGLE).nth(2)
    toggle.evaluate(SCROLL_TO_CENTRE)
    toggle.click()
    editor = phone_page.locator(TAG_EDITOR).nth(2)
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    toggle.evaluate(SCROLL_UNDER_BAR)
    phone_page.evaluate(NEXT_FRAME)

    bar_bottom = phone_page.locator(THREAD_BAR).evaluate(BOX_SCRIPT)["bottom"]
    editor_top = editor.evaluate(BOX_SCRIPT)["top"]
    assert editor_top >= bar_bottom - SUBPIXEL_TOLERANCE_PX
