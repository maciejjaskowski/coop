"""ADR 0054: static chrome strings (headings, buttons, labels, placeholders, tooltips) come from the message catalog."""

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
VIEWPORTS = {"phone": (375, 800), "tablet": (768, 900), "desktop": (1440, 900)}
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
ENGLISH_BUTTON = "#language-switcher button[data-language='en']"
COLLAPSE_ALL = "#collapse-all"
HIDE_OUTDATED = "#hide-outdated"
ADD_COLUMN_LEFT = "#add-column-left"
SEARCH_INPUT = "#thread-search-input"
NEW_SECTION_TOGGLE = "#new-section-toggle"
NEW_SECTION_FORM = "#new-section-form"
NEW_SECTION_TITLE_INPUT = f"{NEW_SECTION_FORM} input[type=text]"
ADD_SHARED_NOTE = "#add-shared-note-btn"
COMMENT_BOX = "textarea[data-compose-for]"
TOC_SELECT = "#toc-select"
TOC_TOGGLE = "#toc-toggle"
AUTO_OPEN_LABEL = "#collapse-controls label"
CONTENTS_HEADING = "#toc"
DRAFT_TITLE = "A half typed section title"
ENGLISH = {
    COLLAPSE_ALL: "Collapse all",
    HIDE_OUTDATED: "Hide outdated",
    ADD_COLUMN_LEFT: "+ Column left",
    NEW_SECTION_TOGGLE: "+ Add a new section",
    ADD_SHARED_NOTE: "+ Add shared note",
}
POLISH = {
    COLLAPSE_ALL: "Zwiń wszystko",
    HIDE_OUTDATED: "Ukryj nieaktualne",
    ADD_COLUMN_LEFT: "+ Kolumna z lewej",
    NEW_SECTION_TOGGLE: "+ Dodaj nową sekcję",
    ADD_SHARED_NOTE: "+ Dodaj notatkę wspólną",
}
POLISH_TITLES = {HIDE_OUTDATED: "Zwiń rozwiązane sekcje", ADD_COLUMN_LEFT: "Dodaj kolumnę po lewej"}
ENGLISH_TITLES = {HIDE_OUTDATED: "Collapse the Resolved sections", ADD_COLUMN_LEFT: "Add column on the left"}
POLISH_SEARCH_PLACEHOLDER = "Szukaj (/)"
ENGLISH_SEARCH_PLACEHOLDER = "Search (/)"
POLISH_COMMENT_PLACEHOLDER = "Napisz komentarz…"
ENGLISH_COMMENT_PLACEHOLDER = "Comment here…"
POLISH_TOC_SELECT_LABEL = "Przejdź do sekcji"
POLISH_COLUMN_PROMPT = "Nazwa kolumny:"
ENGLISH_COLUMN_PROMPT = "Column name:"
POLISH_CONTENTS = "Spis treści"
POLISH_HIDE_CONTENTS = "Ukryj spis treści"
POLISH_SHOW_CONTENTS = "Pokaż spis treści"
RELOAD_MARKER = "window.__noReloadMarker = true"
CATALOG_KEYS = "language => Object.keys(MESSAGE_CATALOGS[language]).sort()"
STATIC_KEYS = """() => {
  const attributes = ["data-i18n-text", "data-i18n-title", "data-i18n-aria-label", "data-i18n-placeholder"];
  return attributes.flatMap(attribute => [...document.querySelectorAll(`[${attribute}]`)].map(element => element.getAttribute(attribute)));
}"""
UNRESOLVED_KEYS = "keys => keys.filter(key => t(key) === key)"


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Chrome"}).json()["slug"]


def open_doc(hub, page, slug, language):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(f"{COMMENT_BOX}", state="attached", timeout=WAIT_MS)


def texts(page, expected):
    return {selector: page.locator(selector).inner_text().strip() for selector in expected}


def test_catalogs_have_the_same_keys(hub, page, slug):
    open_doc(hub, page, slug, "en")
    english = page.evaluate(f"({CATALOG_KEYS})('en')")
    assert english == page.evaluate(f"({CATALOG_KEYS})('pl')")
    assert "common.send" in english


def test_every_key_used_by_the_markup_is_in_the_catalog(hub, page, slug):
    open_doc(hub, page, slug, "en")
    keys = page.evaluate(STATIC_KEYS)
    assert keys
    assert page.evaluate(UNRESOLVED_KEYS, keys) == []


def test_english_chrome_shows_english_text_and_tooltips(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert texts(page, ENGLISH) == ENGLISH
    for selector, title in ENGLISH_TITLES.items():
        assert page.get_attribute(selector, "title") == title
    assert page.get_attribute(SEARCH_INPUT, "placeholder") == ENGLISH_SEARCH_PLACEHOLDER
    assert page.locator(COMMENT_BOX).first.get_attribute("placeholder") == ENGLISH_COMMENT_PLACEHOLDER


@pytest.mark.parametrize("name", VIEWPORTS)
def test_polish_chrome_text_and_tooltips_fit_every_width(hub, browser, slug, name):
    width, height = VIEWPORTS[name]
    page = browser.new_page(viewport={"width": width, "height": height})
    open_doc(hub, page, slug, "pl")
    assert texts(page, POLISH) == POLISH
    for selector, title in POLISH_TITLES.items():
        assert page.get_attribute(selector, "title") == title
    assert page.get_attribute(SEARCH_INPUT, "placeholder") == POLISH_SEARCH_PLACEHOLDER
    assert page.get_attribute(TOC_SELECT, "aria-label") == POLISH_TOC_SELECT_LABEL
    assert page.locator(COMMENT_BOX).first.get_attribute("placeholder") == POLISH_COMMENT_PLACEHOLDER
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_polish_contents_heading_and_toggle(hub, browser, slug):
    page = browser.new_page(viewport={"width": VIEWPORTS["desktop"][0], "height": VIEWPORTS["desktop"][1]})
    open_doc(hub, page, slug, "pl")
    assert POLISH_CONTENTS.lower() in page.locator(CONTENTS_HEADING).inner_text().lower()
    assert page.locator(TOC_TOGGLE).inner_text() == POLISH_HIDE_CONTENTS
    page.click(TOC_TOGGLE)
    assert page.locator(TOC_TOGGLE).inner_text() == POLISH_SHOW_CONTENTS


def test_switching_language_redraws_chrome_without_reload(hub, page, slug):
    open_doc(hub, page, slug, "en")
    page.evaluate(RELOAD_MARKER)

    page.click(POLISH_BUTTON)
    assert texts(page, POLISH) == POLISH
    assert page.locator(COMMENT_BOX).first.get_attribute("placeholder") == POLISH_COMMENT_PLACEHOLDER

    page.click(ENGLISH_BUTTON)
    assert texts(page, ENGLISH) == ENGLISH
    assert page.locator(COMMENT_BOX).first.get_attribute("placeholder") == ENGLISH_COMMENT_PLACEHOLDER
    assert page.evaluate("window.__noReloadMarker") is True


def test_switching_language_keeps_a_half_typed_new_section_form(hub, page, slug):
    open_doc(hub, page, slug, "en")
    page.click(NEW_SECTION_TOGGLE)
    page.fill(NEW_SECTION_TITLE_INPUT, DRAFT_TITLE)

    page.click(POLISH_BUTTON)

    assert page.input_value(NEW_SECTION_TITLE_INPUT) == DRAFT_TITLE
    assert page.locator(NEW_SECTION_FORM).is_visible()


@pytest.mark.parametrize(("language", "prompt_text"), [("pl", POLISH_COLUMN_PROMPT), ("en", ENGLISH_COLUMN_PROMPT)])
def test_column_prompt_uses_the_language(hub, page, slug, language, prompt_text):
    open_doc(hub, page, slug, language)
    messages = []
    page.on("dialog", lambda dialog: (messages.append(dialog.message), dialog.dismiss()))
    page.click(ADD_COLUMN_LEFT)
    assert messages == [prompt_text]


BANNER = "#offline-banner"
STATUS = "#status"
TASKS_BOX = "#toc-tasks"
ATTACH_LABELS = "label:has(input[type=file])"
SEND_BUTTON_POLISH = "form button:has-text('Wyślij')"
FAILED = "[data-send-status=failed]"
POLISH_UNREACHABLE = "Nie można połączyć się z hubem."
ENGLISH_UNREACHABLE = "Cannot reach the hub."
POLISH_UNSENT_ONE = "1 wiadomość nie została jeszcze wysłana"
POLISH_STATUS_LIVE = "na żywo — v"
ENGLISH_STATUS_LIVE = "live — v"
POLISH_ATTACH_TITLE = "Dołącz obraz"
ENGLISH_ATTACH_TITLE = "Attach image"
POLISH_TASK_SUMMARY = "1 nowe · 1 w toku · 1 do przeglądu · 1 gotowe"
ENGLISH_TASK_SUMMARY = "1 new · 1 in progress · 1 review · 1 done"
TASK_STATUS_BADGES = f"{TASKS_BOX} li span.rounded-full"
POLISH_TASK_STATUS_LABELS = ["Nowe", "W toku", "Do przeglądu", "Gotowe"]
ENGLISH_TASK_STATUS_LABELS = ["New", "In progress", "Review", "Done"]
SAMPLE_TASKS = [
    {"id": "t1", "name": "First", "status": "new"},
    {"id": "t2", "name": "Second", "status": "in-progress"},
    {"id": "t3", "name": "Third", "status": "review"},
    {"id": "t4", "name": "Fourth", "status": "done"},
]
RENDER_TASKS = "tasks => { lastTasks = tasks; renderTasksWidget(lastTasks); }"
PLURAL_COUNT_FEW = 3
POLISH_UNSENT_FEW = "3 wiadomości nie zostały jeszcze wysłane"


def test_offline_banner_is_polish_and_follows_a_switch(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    page.wait_for_selector(f"{STATUS}:has-text('{POLISH_STATUS_LIVE}')", timeout=WAIT_MS)
    hub.stop()
    page.wait_for_selector(f"{BANNER}:not(.hidden)", timeout=WAIT_MS)
    page.locator(COMMENT_BOX).first.fill("offline text")
    page.click(SEND_BUTTON_POLISH)
    page.wait_for_selector(FAILED, timeout=WAIT_MS)
    banner = page.locator(BANNER).inner_text()
    assert banner.startswith(POLISH_UNREACHABLE)
    assert POLISH_UNSENT_ONE in banner

    page.click(ENGLISH_BUTTON)
    assert page.locator(BANNER).inner_text().startswith(ENGLISH_UNREACHABLE)
    assert "1 message is not sent yet" in page.locator(BANNER).inner_text()


def test_polish_unsent_note_uses_plural_forms(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    assert page.evaluate("count => t('offline.unsent_saved', { count })", PLURAL_COUNT_FEW).startswith(POLISH_UNSENT_FEW)


def test_tasks_widget_summary_and_labels_follow_the_language(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    page.evaluate(RENDER_TASKS, SAMPLE_TASKS)
    widget = page.locator(TASKS_BOX).inner_text()
    assert POLISH_TASK_SUMMARY in widget
    assert page.locator(TASK_STATUS_BADGES).all_inner_texts() == POLISH_TASK_STATUS_LABELS

    page.click(ENGLISH_BUTTON)
    widget = page.locator(TASKS_BOX).inner_text()
    assert ENGLISH_TASK_SUMMARY in widget
    assert page.locator(TASK_STATUS_BADGES).all_inner_texts() == ENGLISH_TASK_STATUS_LABELS


def test_attach_image_titles_follow_a_runtime_switch(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    titles = page.eval_on_selector_all(ATTACH_LABELS, "labels => labels.map(label => label.title)")
    assert titles and set(titles) == {POLISH_ATTACH_TITLE}

    page.click(ENGLISH_BUTTON)
    titles = page.eval_on_selector_all(ATTACH_LABELS, "labels => labels.map(label => label.title)")
    assert titles and set(titles) == {ENGLISH_ATTACH_TITLE}


def test_status_line_follows_the_language(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    page.wait_for_selector(f"{STATUS}:has-text('{POLISH_STATUS_LIVE}')", timeout=WAIT_MS)
    page.click(ENGLISH_BUTTON)
    assert page.locator(STATUS).inner_text().startswith(ENGLISH_STATUS_LIVE)
