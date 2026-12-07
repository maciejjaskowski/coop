"""ADR 0051 and Consistency principle: a tag editor popover finds its +tag button by a data attribute, not by DOM order."""

import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TAG_EDITOR_TOGGLE = "button:text-is('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
INSERT_BETWEEN_BUTTON_AND_EDITOR = "form => form.insertAdjacentHTML('beforebegin', '<span>inserted</span>')"
FOCUSED_IS = "button => document.activeElement === button"
LINK_ATTRIBUTE = "data-tag-editor-for"
BLUR_FOCUSED = "() => document.activeElement.blur()"


@pytest.fixture
def opened_editor(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    page.locator(TAG_EDITOR_TOGGLE).first.click()
    editor = page.locator(TAG_EDITOR).first
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    return page, editor


def test_toggle_button_names_its_editor_by_section_id(opened_editor):
    page, editor = opened_editor

    section_id = editor.get_attribute("data-section-id")

    assert page.locator(TAG_EDITOR_TOGGLE).first.get_attribute(LINK_ATTRIBUTE) == section_id


def test_escape_returns_focus_to_the_button_when_markup_sits_between_button_and_editor(opened_editor):
    page, editor = opened_editor
    editor.evaluate(INSERT_BETWEEN_BUTTON_AND_EDITOR)
    page.evaluate(BLUR_FOCUSED)

    page.keyboard.press("Escape")

    assert page.locator(TAG_EDITOR_TOGGLE).first.evaluate(FOCUSED_IS)


HOSTILE_SECTION_ID = "a\"b<c>'d"
EDITOR_BY_DATA_ATTRIBUTE = "form[data-section-id]"
BUTTON_BY_DATA_ATTRIBUTE = "button[data-tag-editor-for]"
POSITION_VARIABLE = "--tag-popover-top"
EDITOR_POSITION_SCRIPT = f"form => form.style.getPropertyValue('{POSITION_VARIABLE}')"


def test_hostile_section_id_keeps_button_link_and_position_working(hub, tmp_path, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["id"] = HOSTILE_SECTION_ID
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    page.locator(TAG_EDITOR_TOGGLE).first.click()
    editor = page.locator(EDITOR_BY_DATA_ATTRIBUTE).first
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)

    assert page.locator(BUTTON_BY_DATA_ATTRIBUTE).first.get_attribute(LINK_ATTRIBUTE) == HOSTILE_SECTION_ID
    assert editor.evaluate(EDITOR_POSITION_SCRIPT).endswith("px")
    page.evaluate(BLUR_FOCUSED)
    page.keyboard.press("Escape")
    assert page.locator(TAG_EDITOR_TOGGLE).first.evaluate(FOCUSED_IS)
