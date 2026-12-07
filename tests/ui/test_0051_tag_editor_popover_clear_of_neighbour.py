"""ADR 0051 and No surprises principle: an open tag editor popover does not cover the +tag button of the next section."""

import pytest
from seeding import seed_doc

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TABLET_WIDTH = 768
LAPTOP_WIDTH = 1280
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 900
SECTION_TITLES = ["Alpha section", "Beta section"]
LONG_SECTION_TITLE = "A fairly long section title that pushes the tag button right"
TAG_EDITOR_TOGGLE = "button:text-is('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
OPEN_TAG_EDITOR = "form[id^='tag-editor-']:not(.hidden)"
BOX_SCRIPT = "el => { const r = el.getBoundingClientRect(); return {top: r.top, bottom: r.bottom, left: r.left, right: r.right}; }"
CENTRE_IS_OWN_ELEMENT = """el => {
  const r = el.getBoundingClientRect();
  return document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2) === el;
}"""


@pytest.fixture
def adjacent_sections(hub, page):
    slug = seed_doc("Tags", SECTION_TITLES)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def boxes_overlap(first, second):
    horizontal = first["left"] < second["right"] and second["left"] < first["right"]
    vertical = first["top"] < second["bottom"] and second["top"] < first["bottom"]
    return horizontal and vertical


@pytest.mark.parametrize("width", [TABLET_WIDTH, LAPTOP_WIDTH, DESKTOP_WIDTH])
def test_open_tag_editor_does_not_overlap_the_next_plus_tag_button(adjacent_sections, width):
    page = adjacent_sections
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    page.locator(TAG_EDITOR_TOGGLE).nth(0).click()
    editor = page.locator(TAG_EDITOR).nth(0)
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)

    next_toggle = page.locator(TAG_EDITOR_TOGGLE).nth(1)

    assert not boxes_overlap(editor.evaluate(BOX_SCRIPT), next_toggle.evaluate(BOX_SCRIPT))
    assert next_toggle.evaluate(CENTRE_IS_OWN_ELEMENT)


@pytest.mark.parametrize("width", [TABLET_WIDTH, LAPTOP_WIDTH, DESKTOP_WIDTH])
def test_clicking_the_next_plus_tag_button_opens_its_editor(adjacent_sections, width):
    page = adjacent_sections
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    page.locator(TAG_EDITOR_TOGGLE).nth(0).click()
    page.locator(TAG_EDITOR).nth(0).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)

    page.locator(TAG_EDITOR_TOGGLE).nth(1).click()

    page.locator(TAG_EDITOR).nth(1).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    assert page.locator(OPEN_TAG_EDITOR).count() == 1


def test_open_tag_editor_opens_to_the_left_when_the_right_side_has_no_room(hub, page):
    page.set_viewport_size({"width": TABLET_WIDTH, "height": VIEWPORT_HEIGHT})
    slug = seed_doc("Tags", [LONG_SECTION_TITLE])
    page.goto(f"{hub.url}/{slug}/doc.html")
    toggle = page.locator(TAG_EDITOR_TOGGLE).last
    toggle.click()
    editor = page.locator(OPEN_TAG_EDITOR)
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)

    editor_box = editor.evaluate(BOX_SCRIPT)

    assert editor_box["left"] >= 0
    assert editor_box["right"] <= TABLET_WIDTH
    assert not boxes_overlap(editor_box, toggle.evaluate(BOX_SCRIPT))
