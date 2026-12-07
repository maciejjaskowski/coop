import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
TAG_EDITOR_TOGGLE = "button:has-text('+tag')"
TAG_EDITOR = "form[id^='tag-editor-']"
CANCEL_BUTTON = "form[id^='tag-editor-'] button:has-text('Cancel')"
OUTSIDE_AREA = "#thread-bar"
ESCAPE_KEY = "Escape"
TAB_KEY = "Tab"


@pytest.fixture
def doc_page(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def open_editor(page):
    page.locator(TAG_EDITOR_TOGGLE).first.click()
    editor = page.locator(TAG_EDITOR).first
    editor.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)
    return editor


def test_escape_closes_the_editor_and_focuses_the_tag_button(doc_page):
    editor = open_editor(doc_page)
    doc_page.keyboard.press(ESCAPE_KEY)
    assert editor.is_hidden()
    assert doc_page.evaluate("document.activeElement.textContent.trim()") == "+tag"


def test_escape_closes_the_editor_while_the_input_has_focus(doc_page):
    editor = open_editor(doc_page)
    editor.locator("input[type=text]").focus()
    doc_page.keyboard.press(ESCAPE_KEY)
    assert editor.is_hidden()


def test_click_outside_closes_the_editor(doc_page):
    editor = open_editor(doc_page)
    doc_page.locator(OUTSIDE_AREA).click(position={"x": 1, "y": 1})
    assert editor.is_hidden()


def test_click_inside_keeps_the_editor_open(doc_page):
    editor = open_editor(doc_page)
    editor.locator("input[type=text]").click()
    assert editor.is_visible()


def test_cancel_closes_the_editor(doc_page):
    editor = open_editor(doc_page)
    doc_page.locator(CANCEL_BUTTON).first.click()
    assert editor.is_hidden()


def test_tag_button_closes_the_open_editor(doc_page):
    editor = open_editor(doc_page)
    doc_page.locator(TAG_EDITOR_TOGGLE).first.click()
    assert editor.is_hidden()


def test_escape_without_open_editor_keeps_focus_untouched(doc_page):
    doc_page.keyboard.press(TAB_KEY)
    focused = doc_page.evaluate("document.activeElement.outerHTML")
    doc_page.keyboard.press(ESCAPE_KEY)
    assert doc_page.evaluate("document.activeElement.outerHTML") == focused
