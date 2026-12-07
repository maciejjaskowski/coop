"""ADR 0052 (sensitive-mode amendment): the sensitive note stays visible in the thread bar while the user types far down a long thread."""

import pytest

from interactive_docs import storage
from seeding import VISIBLE_COMMENT_BOX, seed_doc

pytestmark = pytest.mark.ui

SECTION_COUNT = 12
SECTION_TITLES = [f"Section {number}" for number in range(SECTION_COUNT)]
TALL_SECTION_HTML = "<p>filler</p>" * 60
VIEWPORT_HEIGHT = 800
WIDTHS = [1440, 1280, 768, 375]
THREAD_BAR = "#thread-bar"
NOTE = "#sensitive-note"
TITLE = "#thread-bar-title"
PURPOSE = "#thread-purpose"
SWITCHER_PL = "button[data-language=pl]"
POLISH_NOTE = "Tryb poufny: niewysłany tekst nie jest zapisywany."
ENGLISH_NOTE = "Sensitive mode: unsent text is not saved."
LONG_SENTENCE = "A very long sentence that keeps growing until it would take all of the thread bar row "
LONG_SENTENCE_REPEAT_COUNT = 6
LONG_TEXT = LONG_SENTENCE * LONG_SENTENCE_REPEAT_COUNT
NOTE_WITH_LONG_PURPOSE = f"# Heading\n\n{LONG_TEXT}"
SCROLLED_TO_END_JS = "window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1"
SCROLL_TO_END_JS = "window.scrollTo(0, document.documentElement.scrollHeight)"
HORIZONTAL_OVERFLOW_JS = "document.documentElement.scrollWidth > document.documentElement.clientWidth"
TRUNCATED_JS = "element => element.scrollWidth > element.clientWidth"
RECTS_JS = """selectors => Object.fromEntries(selectors.map(selector => {
  const r = document.querySelector(selector).getBoundingClientRect();
  return [selector, {left: r.left, right: r.right, top: r.top, bottom: r.bottom}];
}))"""


def open_long_thread(hub, page, width, title="Long thread", shared_note=None):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    slug = seed_doc(
        title, SECTION_TITLES, lambda section_title: f"<h2>{section_title}</h2>{TALL_SECTION_HTML}", shared_note=shared_note
    )
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(VISIBLE_COMMENT_BOX).last.wait_for()
    page.locator(VISIBLE_COMMENT_BOX).last.focus()
    page.evaluate(SCROLL_TO_END_JS)
    page.wait_for_function(SCROLLED_TO_END_JS)


@pytest.mark.parametrize("width", WIDTHS)
def test_note_is_visible_in_thread_bar_far_down_the_thread_adr_0052(hub, page, monkeypatch, width):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    open_long_thread(hub, page, width)

    rects = page.evaluate(RECTS_JS, [THREAD_BAR, NOTE, TITLE])

    assert page.locator(NOTE).is_visible()
    assert page.locator(NOTE).inner_text() == ENGLISH_NOTE
    assert rects[THREAD_BAR]["top"] <= rects[NOTE]["top"] and rects[NOTE]["bottom"] <= rects[THREAD_BAR]["bottom"]
    assert rects[NOTE]["right"] <= rects[THREAD_BAR]["right"]
    assert rects[NOTE]["top"] >= rects[TITLE]["bottom"]
    assert not page.evaluate(HORIZONTAL_OVERFLOW_JS)


@pytest.mark.parametrize("width", WIDTHS)
def test_note_is_not_cut_off_in_thread_bar_adr_0052(hub, page, monkeypatch, width):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    open_long_thread(hub, page, width)

    assert not page.locator(NOTE).evaluate(TRUNCATED_JS)


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize(
    "title, shared_note",
    [("Long thread", NOTE_WITH_LONG_PURPOSE), (LONG_TEXT, None)],
    ids=["long-purpose-line", "long-title"],
)
def test_note_stays_inside_the_thread_bar_with_a_long_purpose_line_or_title_adr_0052(hub, page, monkeypatch, width, title, shared_note):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    open_long_thread(hub, page, width, title=title, shared_note=shared_note)

    rects = page.evaluate(RECTS_JS, [THREAD_BAR, NOTE, TITLE])

    assert page.locator(PURPOSE).is_visible() == (shared_note is not None)
    assert page.locator(NOTE).inner_text() == ENGLISH_NOTE
    assert not page.locator(NOTE).evaluate(TRUNCATED_JS)
    assert rects[NOTE]["top"] >= rects[TITLE]["bottom"]
    assert rects[THREAD_BAR]["top"] <= rects[NOTE]["top"] and rects[NOTE]["bottom"] <= rects[THREAD_BAR]["bottom"]
    assert rects[NOTE]["right"] <= rects[THREAD_BAR]["right"]
    assert not page.evaluate(HORIZONTAL_OVERFLOW_JS)


def test_note_follows_the_language_adr_0052(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    open_long_thread(hub, page, WIDTHS[0])

    page.locator(SWITCHER_PL).click()

    assert page.locator(NOTE).inner_text() == POLISH_NOTE


@pytest.mark.parametrize("width", WIDTHS)
def test_note_is_not_shown_with_the_mode_off_adr_0052(hub, page, monkeypatch, width):
    monkeypatch.setattr(storage, "SENSITIVE", False)
    open_long_thread(hub, page, width)

    assert not page.locator(NOTE).is_visible()
    assert not page.evaluate(HORIZONTAL_OVERFLOW_JS)
