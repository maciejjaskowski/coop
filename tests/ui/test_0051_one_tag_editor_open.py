import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TAG_EDITOR_TOGGLE = "button:has-text('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
OPEN_TAG_EDITOR = "form[id^='tag-editor-']:not(.hidden)"
VIEWPORT_HEIGHT = 800
SCREENSHOT_WIDTHS = [375, 768, 1440]
SCREENSHOT_DIR = Path(__file__).resolve().parents[2] / "tasks" / "review" / "close-other-tag-editors-when-one-opens" / "screenshots"
SCREENSHOTS_ENABLED = "TAG_EDITOR_SHOTS"


@pytest.fixture
def two_section_page(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def toggle_of(page, index):
    return page.locator(TAG_EDITOR_TOGGLE).nth(index)


def test_opening_a_second_tag_editor_closes_the_first(two_section_page):
    page = two_section_page
    editors = page.locator(TAG_EDITOR)
    toggle_of(page, 0).click()
    editors.nth(0).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    toggle_of(page, 1).click()
    editors.nth(1).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    assert editors.nth(0).is_hidden()
    assert page.locator(OPEN_TAG_EDITOR).count() == 1


def test_reopening_the_first_tag_editor_closes_the_second(two_section_page):
    page = two_section_page
    editors = page.locator(TAG_EDITOR)
    toggle_of(page, 0).click()
    toggle_of(page, 1).click()
    toggle_of(page, 0).click()
    editors.nth(0).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    assert editors.nth(1).is_hidden()
    assert page.locator(OPEN_TAG_EDITOR).count() == 1


@pytest.mark.skipif(SCREENSHOTS_ENABLED not in os.environ, reason="screenshots only when TAG_EDITOR_SHOTS is set")
@pytest.mark.parametrize("width", SCREENSHOT_WIDTHS)
def test_screenshot_with_one_open_tag_editor(two_section_page, width):
    page = two_section_page
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    toggle_of(page, 0).click()
    toggle_of(page, 1).click()
    page.locator(TAG_EDITOR).nth(1).wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SCREENSHOT_DIR / f"one-tag-editor-open-{width}.png"))
