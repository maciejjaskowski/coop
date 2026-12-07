"""ADR 0054: the list page, the archive page and the not-found page render through the message catalog."""

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
VIEWPORTS = {"phone": (375, 800), "tablet": (768, 900), "desktop": (1440, 900)}
HOSTILE_HEADING = "</script><img src=x onerror=alert(1)> <!--<script>"
LIST_HEADING = "h1"
EMPTY_LIST = "#empty"
NEW_THREAD_SUBMIT = "#new-doc-form button"
NEW_THREAD_TITLE = "#new-doc-title"
GEAR = "#settings-toggle"
SETTINGS_PANEL = "#settings-panel"
LANGUAGE_SWITCHER = "#language-switcher"
POLISH_OPTION = f"{LANGUAGE_SWITCHER} button[data-language='pl']"
ENGLISH_OPTION = f"{LANGUAGE_SWITCHER} button[data-language='en']"
LANGUAGE_CONTROL = f"{GEAR}, {SETTINGS_PANEL}, {LANGUAGE_SWITCHER}"
THREAD_CARD_ADD = ".add-thread-in-group"
POLISH_ADD_THREAD = "+ Dodaj wątek"
FOCUS_TABS_LIMIT = 10
TOUCH_MIN_TARGET_PX = 44
DESKTOP_MIN_TARGET_PX = 24
TOUCH_MAX_WIDTH_PX = 768
MIN_CONTRAST_RATIO = 4.5
RECT_SCRIPT = "el => { const r = el.getBoundingClientRect(); return {width: r.width, height: r.height}; }"
CONTRAST_SCRIPT = """el => {
  const channels = text => text.match(/[\\d.]+/g).slice(0, 3).map(Number);
  const luminance = rgb => { const [r, g, b] = rgb.map(v => { const c = v / 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  let background = el;
  while (background && /rgba\\(.*, 0\\)|transparent/.test(getComputedStyle(background).backgroundColor)) background = background.parentElement;
  const l1 = luminance(channels(getComputedStyle(el).color));
  const l2 = luminance(channels(getComputedStyle(background).backgroundColor));
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}"""
NOT_FOUND_BACK = "a[href='/']"
UNKNOWN_DOC_PATH = "/no-such-doc/doc.html"
ARCHIVE_PATH = "/archive"
SEED_TITLE_SELECTOR = "[data-thread-title]"
UNARCHIVE_BUTTON = ".unarchive-doc"
ARCHIVE_BUTTON = ".archive-doc"
LANGUAGE_BY_TEXT = {
    "pl": {
        "list_heading": "Interaktywne dokumenty",
        "submit": "Nowy wątek",
        "placeholder": "Tytuł nowego wątku…",
        "not_found_heading": "Nie znaleziono wątku",
        "not_found_back": "Wróć do wszystkich wątków",
        "archive_heading": "Zarchiwizowane wątki",
        "unarchive": "Przywróć",
        "archive": "Archiwizuj",
        "html_lang": "pl",
    },
    "en": {
        "list_heading": "Interactive docs",
        "submit": "New thread",
        "placeholder": "New thread title…",
        "not_found_heading": "Thread not found",
        "not_found_back": "Back to all threads",
        "archive_heading": "Archived threads",
        "unarchive": "Unarchive",
        "archive": "Archive",
        "html_lang": "en",
    },
}


def open_in_language(hub, page, path, language):
    page.goto(f"{hub.url}/")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.goto(f"{hub.url}{path}")


@pytest.mark.parametrize("language", LANGUAGE_BY_TEXT)
def test_list_page_chrome_is_in_the_ui_language(hub, page, language):
    expected = LANGUAGE_BY_TEXT[language]
    open_in_language(hub, page, "/", language)
    assert page.locator(LIST_HEADING).inner_text() == expected["list_heading"]
    assert page.locator(NEW_THREAD_SUBMIT).inner_text() == expected["submit"]
    assert page.get_attribute(NEW_THREAD_TITLE, "placeholder") == expected["placeholder"]
    assert page.evaluate("document.documentElement.lang") == expected["html_lang"]


@pytest.mark.parametrize("language", LANGUAGE_BY_TEXT)
def test_not_found_page_is_in_the_ui_language(hub, page, language):
    expected = LANGUAGE_BY_TEXT[language]
    open_in_language(hub, page, UNKNOWN_DOC_PATH, language)
    assert page.locator(LIST_HEADING).inner_text() == expected["not_found_heading"]
    assert page.locator(NOT_FOUND_BACK).inner_text() == expected["not_found_back"]
    assert page.title() == expected["not_found_heading"]


@pytest.mark.parametrize("language", LANGUAGE_BY_TEXT)
def test_archive_page_and_archive_button_are_in_the_ui_language(hub, page, language):
    expected = LANGUAGE_BY_TEXT[language]
    page.request.post(f"{hub.url}/api/docs", data={"title": "Gone"})
    page.request.post(f"{hub.url}/api/docs/archive", data={"doc": "gone", "archived": True})
    open_in_language(hub, page, ARCHIVE_PATH, language)
    page.wait_for_selector(UNARCHIVE_BUTTON)
    assert page.locator(LIST_HEADING).inner_text() == expected["archive_heading"]
    assert page.locator(UNARCHIVE_BUTTON).inner_text() == expected["unarchive"]


def test_new_thread_created_in_polish_gets_polish_seed_sections(hub, page):
    open_in_language(hub, page, "/", "pl")
    page.fill(NEW_THREAD_TITLE, "Moj watek")
    page.click(NEW_THREAD_SUBMIT)
    page.wait_for_selector(ARCHIVE_BUTTON)
    state = page.request.get(f"{hub.url}/api/state?doc=moj-watek").json()
    assert [section["title"] for section in state["sections"][:2]] == ["Ogólne", "Artefakty"]


@pytest.mark.parametrize("name", VIEWPORTS)
def test_polish_not_found_page_fits_every_width(hub, browser, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_in_language(hub, page, UNKNOWN_DOC_PATH, "pl")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_hostile_catalog_value_renders_as_text_on_the_not_found_page(hub, page, monkeypatch):
    from interactive_docs import messages

    catalogs = messages.load_catalogs()
    hostile_catalogs = {language: {**catalog, "notfound.heading": HOSTILE_HEADING} for language, catalog in catalogs.items()}
    monkeypatch.setattr(messages, "load_catalogs", lambda: hostile_catalogs)
    open_in_language(hub, page, UNKNOWN_DOC_PATH, "en")
    assert page.locator(LIST_HEADING).inner_text() == HOSTILE_HEADING
    assert page.locator("main img").count() == 0
    assert page.locator(NOT_FOUND_BACK).inner_text() == LANGUAGE_BY_TEXT["en"]["not_found_back"]


def open_settings(hub, page, language="en"):
    open_in_language(hub, page, "/", language)
    page.click(GEAR)
    page.wait_for_selector(POLISH_OPTION, state="visible")


def test_gear_opens_and_closes_the_settings_panel_adr_0054(hub, page):
    open_in_language(hub, page, "/", "en")
    assert not page.locator(SETTINGS_PANEL).is_visible()
    assert page.get_attribute(GEAR, "aria-expanded") == "false"
    page.click(GEAR)
    assert page.locator(SETTINGS_PANEL).is_visible()
    assert page.get_attribute(GEAR, "aria-expanded") == "true"
    page.keyboard.press("Escape")
    assert not page.locator(SETTINGS_PANEL).is_visible()
    assert page.evaluate("document.activeElement.id") == "settings-toggle"


def test_gear_works_from_the_keyboard_adr_0054(hub, page):
    open_in_language(hub, page, "/", "en")
    page.focus(GEAR)
    page.keyboard.press("Enter")
    assert page.locator(SETTINGS_PANEL).is_visible()


def test_gear_switches_the_list_page_language_at_once_adr_0054(hub, page):
    page.request.post(f"{hub.url}/api/docs", data={"title": "Seen"})
    open_settings(hub, page, "en")
    page.wait_for_selector(THREAD_CARD_ADD)
    assert page.locator(LIST_HEADING).inner_text() == LANGUAGE_BY_TEXT["en"]["list_heading"]
    page.evaluate("window.__noReloadMarker = true")
    page.click(POLISH_OPTION)
    assert page.locator(LIST_HEADING).inner_text() == LANGUAGE_BY_TEXT["pl"]["list_heading"]
    assert page.locator(NEW_THREAD_SUBMIT).inner_text() == LANGUAGE_BY_TEXT["pl"]["submit"]
    page.wait_for_function(f"document.querySelector('{THREAD_CARD_ADD}').textContent === '{POLISH_ADD_THREAD}'")
    assert page.get_attribute(POLISH_OPTION, "aria-pressed") == "true"
    assert page.get_attribute(ENGLISH_OPTION, "aria-pressed") == "false"
    assert page.get_attribute(GEAR, "aria-label") == "Ustawienia"
    assert page.evaluate("document.documentElement.lang") == "pl"
    assert page.evaluate("window.__noReloadMarker") is True


def test_gear_choice_is_stored_and_survives_a_reload_adr_0054(hub, page):
    open_settings(hub, page, "en")
    page.click(POLISH_OPTION)
    assert page.evaluate(f"localStorage.getItem('{LANGUAGE_STORAGE_KEY}')") == "pl"
    page.reload()
    assert page.locator(LIST_HEADING).inner_text() == LANGUAGE_BY_TEXT["pl"]["list_heading"]


@pytest.mark.parametrize("path", ["/archive", UNKNOWN_DOC_PATH])
def test_stored_choice_carries_over_to_archive_and_not_found_pages_adr_0054(hub, page, path):
    open_settings(hub, page, "en")
    page.click(POLISH_OPTION)
    page.goto(f"{hub.url}{path}")
    expected = "archive_heading" if path == ARCHIVE_PATH else "not_found_heading"
    assert page.locator(LIST_HEADING).inner_text() == LANGUAGE_BY_TEXT["pl"][expected]


@pytest.mark.parametrize("path", ["/archive", UNKNOWN_DOC_PATH])
def test_archive_and_not_found_pages_have_no_language_control_adr_0054(hub, page, path):
    page.goto(f"{hub.url}{path}")
    page.wait_for_selector(LIST_HEADING)
    assert page.locator(LANGUAGE_CONTROL).count() == 0


def test_stored_choice_carries_over_to_the_doc_page_adr_0054(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Carry"}).json()["slug"]
    open_settings(hub, page, "en")
    page.click(POLISH_OPTION)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("#language-switcher button[data-language='pl'][aria-pressed='true']")


@pytest.mark.parametrize("name", VIEWPORTS)
def test_gear_and_options_meet_the_touch_target_size_adr_0054(hub, browser, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_settings(hub, page)
    minimum = TOUCH_MIN_TARGET_PX if width <= TOUCH_MAX_WIDTH_PX else DESKTOP_MIN_TARGET_PX
    for selector in (GEAR, POLISH_OPTION, ENGLISH_OPTION):
        rect = page.locator(selector).evaluate(RECT_SCRIPT)
        assert rect["width"] >= minimum and rect["height"] >= minimum, (selector, rect)


def test_gear_and_options_have_readable_contrast_and_visible_focus_adr_0054(hub, page):
    open_in_language(hub, page, "/", "en")
    page.click(GEAR)
    for selector in (GEAR, POLISH_OPTION, ENGLISH_OPTION):
        assert page.locator(selector).evaluate(CONTRAST_SCRIPT) >= MIN_CONTRAST_RATIO, selector


def test_gear_shows_a_focus_ring_when_reached_by_keyboard_adr_0054(hub, page):
    open_in_language(hub, page, "/", "en")
    for _ in range(FOCUS_TABS_LIMIT):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement.id") == "settings-toggle":
            break
    assert page.evaluate("document.activeElement.id") == "settings-toggle"
    assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") == "solid"
    assert page.evaluate("getComputedStyle(document.activeElement).outlineWidth") == "2px"


@pytest.mark.parametrize("name", VIEWPORTS)
def test_list_page_with_open_settings_fits_every_width_adr_0054(hub, browser, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_settings(hub, page, "pl")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
