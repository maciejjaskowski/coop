"""ADR 0054: the index page badge, Archive button and New thread button come from the message catalog in every language."""

import pytest

from interactive_docs import messages, storage

pytestmark = pytest.mark.ui

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
CHROME_DOC_TITLE = "Chrome"
SENSITIVE_BADGE = "#sensitive-badge"
ARCHIVE_BUTTON = ".archive-doc"
NEW_THREAD_SUBMIT = "#new-doc-form button"
THREAD_LINK = "a.thread-link"
CHROME_KEYS = {
    SENSITIVE_BADGE: "index.sensitive_badge",
    ARCHIVE_BUTTON: "index.archive",
    NEW_THREAD_SUBMIT: "index.new_thread_submit",
}
LANGUAGES = sorted(messages.load_catalogs())


def open_index(hub, page, language):
    page.goto(f"{hub.url}/")
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [LANGUAGE_STORAGE_KEY, language])
    page.goto(f"{hub.url}/")
    page.wait_for_selector(ARCHIVE_BUTTON)


@pytest.mark.parametrize("language", LANGUAGES)
def test_index_badge_archive_and_new_thread_match_the_catalog(hub, page, monkeypatch, language):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    page.request.post(f"{hub.url}/api/docs", data={"title": CHROME_DOC_TITLE})
    open_index(hub, page, language)
    catalog = messages.load_catalogs()[language]
    assert page.locator(THREAD_LINK, has_text=CHROME_DOC_TITLE).count() == 1
    for selector, key in CHROME_KEYS.items():
        assert page.locator(selector).first.inner_text() == catalog[key]


def test_index_chrome_differs_between_languages(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    page.request.post(f"{hub.url}/api/docs", data={"title": CHROME_DOC_TITLE})
    seen = {}
    for language in LANGUAGES:
        open_index(hub, page, language)
        seen[language] = [page.locator(selector).first.inner_text() for selector in CHROME_KEYS]
    assert len(set(map(tuple, seen.values()))) == len(LANGUAGES)
    for texts in zip(*seen.values()):
        assert len(set(texts)) == len(LANGUAGES)
