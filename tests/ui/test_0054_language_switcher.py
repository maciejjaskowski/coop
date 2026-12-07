"""ADR 0054: the language switcher changes the UI language without a reload and persists the choice."""

import pytest

from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
SWITCHER = "#language-switcher"
POLISH_BUTTON = f"{SWITCHER} button[data-language='pl']"
ENGLISH_BUTTON = f"{SWITCHER} button[data-language='en']"
PRESSED_ATTRIBUTE = "aria-pressed"
WAIT_MS = 15000
TOUCH_MIN_TARGET_PX = 44
TOUCH_MAX_WIDTH_PX = 768
VIEWPORTS = {"phone": (375, 800), "tablet": (768, 900), "desktop": (1440, 900)}
KEYBOARD_VIEWPORTS = ["phone", "desktop"]
ENGLISH_LABEL = "Language"
POLISH_LABEL = "Język"
POLISH_NAME = "Polski"
ENGLISH_NAME = "English"
FOCUS_STEPS_LIMIT = 80
LONG_TITLE = "A fairly long thread title for review purposes"
PHONE_WIDTH_PX = 375
MIN_READABLE_BAR_TITLE_WIDTH_PX = 100
BAR_TITLE = "#thread-bar-title"
OLD_COMMENT_TS = "2020-03-01T14:32:00Z"
OLD_COMMENT_TIME = f"time[datetime='{OLD_COMMENT_TS}']"
RELOAD_MARKER = "window.__noReloadMarker = true"
FORMAT_SAMPLE_TIME = (
    "formatCommentTime('2020-03-01T14:32:00Z', new Date('2020-06-01T00:00:00Z'), catalogLanguage(), 'UTC')"
)


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Switcher"}).json()["slug"]


def add_old_comment(slug):
    state = load_doc_state(slug)
    state.sections[0].comments.append(CommentEntry(id="old-comment", text="from long ago", ts=OLD_COMMENT_TS))
    write_doc_state(slug, state)


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(POLISH_BUTTON, timeout=WAIT_MS)


def open_doc_in_browser_language(hub, browser, slug, language):
    page = browser.new_context(locale=language).new_page()
    open_doc(hub, page, slug)
    return page


def pressed(page, selector):
    return page.locator(selector).get_attribute(PRESSED_ATTRIBUTE)


def stored_language(page):
    return page.evaluate(f"localStorage.getItem('{LANGUAGE_STORAGE_KEY}')")


def test_switcher_lists_both_languages(hub, page, slug):
    open_doc(hub, page, slug)
    assert page.locator(POLISH_BUTTON).inner_text() == POLISH_NAME
    assert page.locator(ENGLISH_BUTTON).inner_text() == ENGLISH_NAME
    assert page.locator(f"{SWITCHER} button").count() == 2


def test_switcher_marks_browser_language_when_nothing_is_stored(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "pl-PL")
    assert pressed(page, POLISH_BUTTON) == "true"
    assert pressed(page, ENGLISH_BUTTON) == "false"
    assert page.get_attribute("html", "lang") == "pl"


def test_choosing_polish_applies_without_reload_and_stores_choice(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "en-US")
    page.evaluate(RELOAD_MARKER)
    assert pressed(page, ENGLISH_BUTTON) == "true"
    assert page.get_attribute(SWITCHER, "aria-label") == ENGLISH_LABEL

    page.click(POLISH_BUTTON)

    assert pressed(page, POLISH_BUTTON) == "true"
    assert pressed(page, ENGLISH_BUTTON) == "false"
    assert page.get_attribute(SWITCHER, "aria-label") == POLISH_LABEL
    assert page.get_attribute("html", "lang") == "pl"
    assert stored_language(page) == "pl"
    assert page.evaluate("window.__noReloadMarker") is True


def test_choice_survives_reload_over_browser_language(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "en-US")
    page.click(POLISH_BUTTON)
    page.reload()
    page.wait_for_selector(POLISH_BUTTON, timeout=WAIT_MS)
    assert pressed(page, POLISH_BUTTON) == "true"
    assert page.get_attribute("html", "lang") == "pl"


def test_switching_back_to_english_replaces_stored_choice(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "pl-PL")
    page.click(ENGLISH_BUTTON)
    assert pressed(page, ENGLISH_BUTTON) == "true"
    assert stored_language(page) == "en"
    assert page.get_attribute(SWITCHER, "aria-label") == ENGLISH_LABEL


def test_switching_redraws_comment_times_in_the_chosen_language(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "en-US")
    english = page.evaluate(FORMAT_SAMPLE_TIME)
    page.click(POLISH_BUTTON)
    assert page.evaluate(FORMAT_SAMPLE_TIME) != english


def test_switching_redraws_the_time_of_a_comment_already_on_the_page(hub, browser, slug):
    add_old_comment(slug)
    page = open_doc_in_browser_language(hub, browser, slug, "en-US")
    page.wait_for_selector(OLD_COMMENT_TIME, timeout=WAIT_MS)
    english = page.locator(OLD_COMMENT_TIME).first.inner_text()

    page.click(POLISH_BUTTON)

    assert page.locator(OLD_COMMENT_TIME).first.inner_text() != english


def test_long_title_stays_readable_in_the_bar_at_phone_width(hub, browser):
    page = browser.new_page(viewport={"width": PHONE_WIDTH_PX, "height": 800})
    long_slug = page.request.post(f"{hub.url}/api/docs", data={"title": LONG_TITLE}).json()["slug"]
    open_doc(hub, page, long_slug)
    page.wait_for_function("document.getElementById('status').textContent.startsWith('live')", timeout=WAIT_MS)
    assert page.locator(BAR_TITLE).bounding_box()["width"] >= MIN_READABLE_BAR_TITLE_WIDTH_PX


def test_storage_failure_still_switches_the_language(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "en-US")
    page.evaluate("() => { Storage.prototype.setItem = () => { throw new Error('blocked'); }; }")
    page.click(POLISH_BUTTON)
    assert pressed(page, POLISH_BUTTON) == "true"


@pytest.mark.parametrize("name", VIEWPORTS)
def test_switcher_fits_touch_targets_and_page_does_not_overflow(hub, browser, slug, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_doc(hub, page, slug)
    for selector in (POLISH_BUTTON, ENGLISH_BUTTON):
        box = page.locator(selector).bounding_box()
        assert box["x"] >= 0 and box["x"] + box["width"] <= width
        if width <= TOUCH_MAX_WIDTH_PX:
            assert box["height"] >= TOUCH_MIN_TARGET_PX and box["width"] >= TOUCH_MIN_TARGET_PX
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


@pytest.mark.parametrize("name", KEYBOARD_VIEWPORTS)
def test_keyboard_only_switch_with_visible_focus(hub, browser, slug, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_doc(hub, page, slug)
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', 'en')")
    page.reload()
    page.wait_for_selector(POLISH_BUTTON, timeout=WAIT_MS)
    for _ in range(FOCUS_STEPS_LIMIT):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement.dataset.language") == "pl":
            break
    else:
        pytest.fail("Polish button never received keyboard focus")
    assert page.evaluate("document.activeElement.matches(':focus-visible')")
    assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"

    page.keyboard.press("Enter")

    assert pressed(page, POLISH_BUTTON) == "true"
    assert stored_language(page) == "pl"
    assert page.evaluate("document.activeElement.dataset.language") == "pl"
