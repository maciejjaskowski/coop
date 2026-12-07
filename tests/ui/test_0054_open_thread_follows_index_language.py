"""ADR 0054: a thread open in the index page iframe and the slug notice follow a language switch without a reload."""

import pytest

from interactive_docs import messages

pytestmark = pytest.mark.ui

OVERLONG_TITLE_LENGTH = 300
NOTICE = "#new-doc-notice"
SETTINGS_TOGGLE = "#settings-toggle"
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
FRAME = "#doc-frame"
WAIT_TIMEOUT_MS = 15000
CATALOGS = messages.load_catalogs()
FRAME_TEXT_KEY = "language.switcher"
FRAME_SWITCHER = "#language-switcher"
NEW_DOC_TITLE = "#new-doc-title"
NO_RELOAD_MARKER = "window.__noReloadMarker"
NOTICE_KEY = "index.slug_shortened"


def open_thread_with_shortened_slug(hub, page):
    page.goto(f"{hub.url}/")
    page.fill(NEW_DOC_TITLE, "a" * OVERLONG_TITLE_LENGTH)
    page.press(NEW_DOC_TITLE, "Enter")
    page.wait_for_selector(f"{NOTICE}:not(.hidden)", timeout=WAIT_TIMEOUT_MS)
    page.wait_for_selector(f"{FRAME}:not(.hidden)", timeout=WAIT_TIMEOUT_MS)
    frame = page.frame_locator(FRAME)
    frame.locator(POLISH_BUTTON).wait_for(timeout=WAIT_TIMEOUT_MS)
    return frame


def switch_index_to_polish(page):
    page.click(SETTINGS_TOGGLE)
    page.click(POLISH_BUTTON)


def test_open_thread_redraws_in_the_language_chosen_on_the_index_page(hub, page):
    frame = open_thread_with_shortened_slug(hub, page)
    page.evaluate(f"{NO_RELOAD_MARKER} = true")
    english_label = CATALOGS["en"][FRAME_TEXT_KEY]
    polish_label = CATALOGS["pl"][FRAME_TEXT_KEY]
    assert frame.locator(FRAME_SWITCHER).get_attribute("aria-label") == english_label

    switch_index_to_polish(page)

    page.wait_for_function(
        "label => document.getElementById('doc-frame').contentDocument"
        ".getElementById('language-switcher').getAttribute('aria-label') === label",
        arg=polish_label,
        timeout=WAIT_TIMEOUT_MS,
    )
    assert frame.locator(POLISH_BUTTON).get_attribute("aria-pressed") == "true"
    assert page.evaluate(NO_RELOAD_MARKER) is True


def test_shown_slug_notice_follows_the_language_switch(hub, page):
    open_thread_with_shortened_slug(hub, page)
    english_text = page.inner_text(NOTICE)

    switch_index_to_polish(page)

    polish_prefix = CATALOGS["pl"][NOTICE_KEY].split("{slug}")[0]
    page.wait_for_function(
        "prefix => document.getElementById('new-doc-notice').textContent.startsWith(prefix)",
        arg=polish_prefix,
        timeout=WAIT_TIMEOUT_MS,
    )
    assert page.inner_text(NOTICE) != english_text
