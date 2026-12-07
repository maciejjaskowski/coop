import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
SUBPIXEL_TOLERANCE_PX = 1
POPOVER_WIDTH_PX = 384
PHONE_TOUCH_TARGET_PX = 44
PHONE_CONTROLS = ["form[id^='tag-editor-'] input[type=text]", "form[id^='tag-editor-'] button:has-text('Save')", "form[id^='tag-editor-'] button:has-text('Cancel')"]
TAG_EDITOR_TOGGLE = "button:has-text('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
BOX_SCRIPT = "el => { const r = el.getBoundingClientRect(); return {left: r.left, right: r.right, width: r.width, height: r.height}; }"
LONG_TAGS = ["alpha-long-tag", "beta-long-tag", "gamma-long-tag"]


def open_tag_editor(hub, tmp_path, page, width, tags):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["tags"] = tags
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    page.locator(TAG_EDITOR_TOGGLE).first.click()
    editor = page.locator(TAG_EDITOR).first
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    return editor


@pytest.mark.parametrize("tags", [[], LONG_TAGS])
def test_open_tag_editor_is_inside_the_phone_viewport(hub, tmp_path, page, tags):
    box = open_tag_editor(hub, tmp_path, page, PHONE_WIDTH, tags).evaluate(BOX_SCRIPT)
    assert box["left"] >= -SUBPIXEL_TOLERANCE_PX
    assert box["right"] <= PHONE_WIDTH + SUBPIXEL_TOLERANCE_PX


@pytest.mark.parametrize("width", [TABLET_WIDTH, DESKTOP_WIDTH])
def test_open_tag_editor_keeps_its_popover_width_and_sits_beside_its_button_at_wide_viewports(hub, tmp_path, page, width):
    box = open_tag_editor(hub, tmp_path, page, width, LONG_TAGS).evaluate(BOX_SCRIPT)
    toggle = page.locator(TAG_EDITOR_TOGGLE).first.evaluate(BOX_SCRIPT)
    assert box["width"] == pytest.approx(POPOVER_WIDTH_PX, abs=SUBPIXEL_TOLERANCE_PX)
    beside_on_right = box["left"] >= toggle["right"]
    beside_on_left = box["right"] <= toggle["left"]
    assert beside_on_right or beside_on_left
    assert box["right"] <= width


@pytest.mark.parametrize("selector", PHONE_CONTROLS)
def test_tag_editor_controls_meet_the_phone_touch_target(hub, tmp_path, page, selector):
    open_tag_editor(hub, tmp_path, page, PHONE_WIDTH, [])
    box = page.locator(selector).first.evaluate(BOX_SCRIPT)
    assert box["height"] >= PHONE_TOUCH_TARGET_PX - SUBPIXEL_TOLERANCE_PX
