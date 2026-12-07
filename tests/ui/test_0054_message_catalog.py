"""ADR 0054: message catalog mechanism, language resolution and English fallback, in a real browser."""

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
POLISH_BROWSER = "pl-PL"
ENGLISH_BROWSER = "en-US"
POLISH = "pl"
ENGLISH = "en"
WAIT_MS = 15000
PLURAL_KEY = "test.comments"
ENGLISH_ONLY_KEY = "test.english_only"
GREETING_KEY = "test.greeting"
OTHER_ONLY_KEY = "test.other_only"
POLISH_COUNTS = {1: "1 komentarz", 2: "2 komentarze", 5: "5 komentarzy", 22: "22 komentarze", 12: "12 komentarzy", 1.5: "1.5 komentarza"}
SEED_CATALOGS = """() => {
  MESSAGE_CATALOGS.en["test.english_only"] = "English only";
  MESSAGE_CATALOGS.en["test.greeting"] = "Hello {name}";
  MESSAGE_CATALOGS.pl["test.greeting"] = "Czesc {name}";
  MESSAGE_CATALOGS.pl["test.other_only"] = {other: "{count} rzeczy"};
  MESSAGE_CATALOGS.en["test.comments"] = {one: "{count} comment", other: "{count} comments"};
  MESSAGE_CATALOGS.pl["test.comments"] = {one: "{count} komentarz", few: "{count} komentarze", many: "{count} komentarzy", other: "{count} komentarza"};
}"""


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Catalog"}).json()["slug"]


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_function("typeof t === 'function'", timeout=WAIT_MS)
    page.evaluate(SEED_CATALOGS)


def open_doc_in_browser_language(hub, browser, slug, language):
    context = browser.new_context(locale=language)
    page = context.new_page()
    open_doc(hub, page, slug)
    return page


def test_browser_language_decides_without_stored_key(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    assert page.evaluate("catalogLanguage()") == POLISH
    assert page.evaluate(f"t('{GREETING_KEY}', {{name: 'Ala'}})") == "Czesc Ala"


def test_stored_key_decides_over_browser_language(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{ENGLISH}')")
    assert page.evaluate("catalogLanguage()") == ENGLISH
    assert page.evaluate(f"t('{GREETING_KEY}', {{name: 'Ala'}})") == "Hello Ala"


def test_unsupported_browser_language_falls_back_to_english(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, "de-DE")
    assert page.evaluate("catalogLanguage()") == ENGLISH


def test_unsupported_stored_key_is_skipped(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', 'de')")
    assert page.evaluate("catalogLanguage()") == POLISH


def test_missing_key_in_language_shows_english_text(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    assert page.evaluate(f"t('{ENGLISH_ONLY_KEY}')") == "English only"


def test_key_missing_everywhere_shows_the_key(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, ENGLISH_BROWSER)
    assert page.evaluate("t('test.unknown')") == "test.unknown"


def test_polish_plural_categories(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    for count, expected in POLISH_COUNTS.items():
        assert page.evaluate(f"t('{PLURAL_KEY}', {{count: {count}}})") == expected


def test_english_plural_categories(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, ENGLISH_BROWSER)
    assert page.evaluate(f"t('{PLURAL_KEY}', {{count: 1}})") == "1 comment"
    assert page.evaluate(f"t('{PLURAL_KEY}', {{count: 3}})") == "3 comments"


def test_comment_time_still_follows_ui_language(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    assert page.evaluate("uiLanguage()") == POLISH_BROWSER


def test_plural_entry_without_needed_category_uses_other(hub, browser, slug):
    page = open_doc_in_browser_language(hub, browser, slug, POLISH_BROWSER)
    assert page.evaluate(f"t('{OTHER_ONLY_KEY}', {{count: 1}})") == "1 rzeczy"
