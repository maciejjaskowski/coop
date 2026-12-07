"""ADR 0054: the shared note section title follows the UI language, whatever title the doc stores."""

import json

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
ENGLISH_BUTTON = "#language-switcher button[data-language='en']"
COMMENT_BOX = "textarea[data-compose-for]"
SHARED_NOTE_SECTION_ID = "notatka-wspolna"
SHARED_NOTE_TITLE = f".shared-note-section[data-section-id='{SHARED_NOTE_SECTION_ID}'] span.text-xl"
TOC_ENTRY = f"#toc a[data-toc-id='{SHARED_NOTE_SECTION_ID}']"
EDIT_BUTTON = ".shared-note-section button[onclick='editSharedNote()']"
ENGLISH_TITLE = "Shared note"
POLISH_TITLE = "Notatka wspólna"
CUSTOM_TITLE = "Moja notatka"
TITLES = {"en": ENGLISH_TITLE, "pl": POLISH_TITLE}
OTHER_LANGUAGE = {"en": "pl", "pl": "en"}
GENERAL_SECTION_ID = "general"
TOC_SELECT_OPTION = f"#toc-select option[value='{SHARED_NOTE_SECTION_ID}']"
THREAD_BAR_SECTION = "#thread-bar-section"
EVIDENCE_SECTION_LINK = ".evidence-section-link"
REPLY_TEXT = "Answer with evidence"
SEARCH_RESULT_HOLDER = "#search-result-holder"


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Shared note title"}).json()["slug"]


def store_title(tmp_path, slug, title):
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    for section in state["sections"]:
        if section["id"] == SHARED_NOTE_SECTION_ID:
            section["title"] = title
    state_file.write_text(json.dumps(state))


def open_doc(hub, page, slug, language):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(COMMENT_BOX, state="attached", timeout=WAIT_MS)
    page.wait_for_selector(SHARED_NOTE_TITLE, timeout=WAIT_MS)


def test_stored_title_is_polish_adr_0054(hub, page, slug):
    state = page.request.get(f"{hub.url}/api/state?doc={slug}").json()
    stored = {section["id"]: section["title"] for section in state["sections"]}
    assert stored[SHARED_NOTE_SECTION_ID] == POLISH_TITLE


def test_english_shows_the_english_title_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == ENGLISH_TITLE
    assert page.locator(TOC_ENTRY).inner_text().strip() == ENGLISH_TITLE


def test_polish_shows_the_polish_title_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == POLISH_TITLE
    assert page.locator(TOC_ENTRY).inner_text().strip() == POLISH_TITLE


def test_title_follows_a_language_switch_without_reload_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    page.click(ENGLISH_BUTTON)
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == ENGLISH_TITLE
    assert page.locator(TOC_ENTRY).inner_text().strip() == ENGLISH_TITLE
    page.click(POLISH_BUTTON)
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == POLISH_TITLE


def test_edit_mode_shows_the_english_title_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    page.click(EDIT_BUTTON)
    page.wait_for_selector(f"{SHARED_NOTE_TITLE} >> text={ENGLISH_TITLE}", timeout=WAIT_MS)
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == ENGLISH_TITLE


@pytest.mark.parametrize("language", TITLES)
def test_stored_custom_title_is_shown_as_written_adr_0054(hub, page, slug, tmp_path, language):
    store_title(tmp_path, slug, CUSTOM_TITLE)
    open_doc(hub, page, slug, language)
    assert page.locator(SHARED_NOTE_TITLE).inner_text().strip() == CUSTOM_TITLE
    assert page.locator(TOC_ENTRY).inner_text().strip() == CUSTOM_TITLE


@pytest.mark.parametrize("language", TITLES)
def test_contents_select_option_follows_the_language_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language)
    assert page.locator(TOC_SELECT_OPTION).text_content().strip() == TITLES[language]


@pytest.mark.parametrize("language", TITLES)
def test_thread_bar_follows_the_language_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language)
    page.evaluate(f"scrollToSection('{SHARED_NOTE_SECTION_ID}')")
    page.wait_for_function(
        f"document.querySelector('{THREAD_BAR_SECTION}').textContent.trim() === '{TITLES[language]}'", timeout=WAIT_MS
    )


@pytest.mark.parametrize("language", TITLES)
def test_evidence_link_follows_the_language_adr_0054(hub, page, slug, language):
    response = page.request.post(
        f"{hub.url}/api/reply",
        data={"doc": slug, "section_id": GENERAL_SECTION_ID, "text": REPLY_TEXT, "evidence": [{"section_id": SHARED_NOTE_SECTION_ID}]},
    )
    assert response.ok, response.text()
    open_doc(hub, page, slug, language)
    page.wait_for_selector(EVIDENCE_SECTION_LINK, timeout=WAIT_MS)
    assert page.locator(EVIDENCE_SECTION_LINK).inner_text().strip() == TITLES[language]


@pytest.mark.parametrize("language", TITLES)
def test_resolve_error_names_the_localized_title_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language)
    message = page.evaluate(f"resolveSaveFailedMessage('{SHARED_NOTE_SECTION_ID}')")
    assert TITLES[language] in message
    assert TITLES[OTHER_LANGUAGE[language]] not in message


@pytest.mark.parametrize("language", TITLES)
def test_history_search_hit_follows_the_language_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language)
    page.evaluate(
        """match => {
          const holder = document.createElement('div');
          holder.id = 'search-result-holder';
          holder.innerHTML = searchMatchHtml(match, 0);
          document.body.append(holder);
        }""",
        {"kind": "reply", "section_id": SHARED_NOTE_SECTION_ID, "section_title": POLISH_TITLE, "snippet": "s", "ts": "2026-12-06T10:00:00Z"},
    )
    assert TITLES[language] in page.locator(SEARCH_RESULT_HOLDER).inner_text()


@pytest.mark.parametrize("language", TITLES)
def test_history_search_hit_keeps_a_custom_title_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language)
    page.evaluate(
        """match => {
          const holder = document.createElement('div');
          holder.id = 'search-result-holder';
          holder.innerHTML = searchMatchHtml(match, 0);
          document.body.append(holder);
        }""",
        {"kind": "reply", "section_id": SHARED_NOTE_SECTION_ID, "section_title": CUSTOM_TITLE, "snippet": "s", "ts": "2026-12-06T10:00:00Z"},
    )
    assert CUSTOM_TITLE in page.locator(SEARCH_RESULT_HOLDER).inner_text()


def test_history_search_hit_escapes_the_section_title_adr_0054(hub, page, slug):
    hostile_title = "<img src=x onerror=alert(1)>"
    open_doc(hub, page, slug, "en")
    page.evaluate(
        """match => {
          const holder = document.createElement('div');
          holder.id = 'search-result-holder';
          holder.innerHTML = searchMatchHtml(match, 0);
          document.body.append(holder);
        }""",
        {"kind": "reply", "section_id": "other-section", "section_title": hostile_title, "snippet": "s", "ts": "2026-12-06T10:00:00Z"},
    )
    assert page.locator(f"{SEARCH_RESULT_HOLDER} img").count() == 0
    assert hostile_title in page.locator(SEARCH_RESULT_HOLDER).inner_text()
