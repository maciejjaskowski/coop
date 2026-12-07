"""ADR 0051: tags in the section header chips are inert text, in a real browser."""

import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
IMG_FLAG = "__pwn_chip_img"
ATTR_FLAG = "__pwn_chip_attr"
FLAGS = [IMG_FLAG, ATTR_FLAG]
BROKEN_IMAGE = "x"
HOSTILE_TAGS = [
    f'<img src="{BROKEN_IMAGE}" onerror="window.{IMG_FLAG}=1">',
    f'" onfocus="window.{ATTR_FLAG}=1" autofocus="',
    "done",
]
CHIPS = "#columns [data-tag-chip]"
TAG_EDITOR_INPUT = "form[id^='tag-editor-'] input[type=text]"
FRAME_SETTLE_SCRIPT = "new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"
INJECTED_ELEMENTS = "#columns img, #columns [onerror], #columns [onfocus]"
TAG_EDITOR_TOGGLE = "button:has-text('+tag')"


def seed_tags(hub, tmp_path, page, tags):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["tags"] = tags
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def assert_nothing_executed(page):
    page.evaluate(FRAME_SETTLE_SCRIPT)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag


def test_hostile_tags_are_shown_as_text_in_the_section_header(hub, tmp_path, page):
    seed_tags(hub, tmp_path, page, HOSTILE_TAGS)
    assert_nothing_executed(page)
    assert page.locator(CHIPS).all_inner_texts() == HOSTILE_TAGS
    assert page.locator(INJECTED_ELEMENTS).count() == 0


def test_hostile_pending_tags_are_shown_as_text(hub, tmp_path, page):
    seed_tags(hub, tmp_path, page, [])
    page.locator(TAG_EDITOR_TOGGLE).first.click()
    editor_input = page.locator(TAG_EDITOR_INPUT).first
    editor_input.fill(HOSTILE_TAGS[0])
    editor_input.press("Enter")
    page.wait_for_selector(CHIPS, timeout=RENDER_TIMEOUT_MS)
    assert_nothing_executed(page)
    assert page.locator(INJECTED_ELEMENTS).count() == 0
    assert HOSTILE_TAGS[0] in page.locator(CHIPS).all_inner_texts()
