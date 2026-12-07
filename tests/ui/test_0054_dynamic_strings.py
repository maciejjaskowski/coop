"""ADR 0054: status labels, errors, toasts and counts follow the UI language, with Polish plural forms."""

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
SERVER_ERROR_STATUS = 500
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
ENGLISH_BUTTON = "#language-switcher button[data-language='en']"
COMMENT_BOX = "textarea[data-compose-for]"
STATUS_LINE = "#status"
SEARCH_INPUT = "#thread-search-input"
SEARCH_PANEL = "#thread-search-results"
SAVE_ERROR = "#resolve-save-error"
SAVE_ERROR_TEXT = "#resolve-save-error span"
RESOLVE_BUTTON = "button.resolve-toggle"
SECTION_TITLE = "Alpha"
HOSTILE_MARKUP = '<img src=x onerror="window.pwned = 1">'
HOSTILE_DOLLARS = "$& $1 $$ $`"
MARKUP_TEST_KEY = "test.markup"
MARKUP_TEST_TEXT = "<b>{count}</b> {from} {to}"
DETAILS = "details[data-collapse-id]"
TOC_STATUS_CHIP = "#toc span.toc-chip"
SEND_BUTTON_POLISH = "Wyślij"
SEND_BUTTON_ENGLISH = "Send"
SENDING = "[data-send-status=sending]"
SENT = "[data-send-status=sent]"
FAILED = "[data-send-status=failed]"
CACHE_TITLE = "#toc-metrics svg title"
COUNTS = [0, 1, 2, 5, 22]
POLISH_DAYS_AGO_SAME_FORM_AFTER_ONE = {0: "0 dni temu", 1: "1 dzień temu", 2: "2 dni temu", 5: "5 dni temu", 22: "22 dni temu"}
ENGLISH_DAYS_AGO = {count: f"{count}d ago" for count in COUNTS}
POLISH_ERRORS = {
    0: "0 błędów zbierania metryk dla tego agenta",
    1: "1 błąd zbierania metryk dla tego agenta",
    2: "2 błędy zbierania metryk dla tego agenta",
    5: "5 błędów zbierania metryk dla tego agenta",
    22: "22 błędy zbierania metryk dla tego agenta",
}
MS_PER_DAY = 86400000
MS_PER_MINUTE = 60000


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Dynamic"}).json()["slug"]


def open_doc(hub, page, slug, language):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(COMMENT_BOX, state="attached", timeout=WAIT_MS)


def add_section(page, hub, slug, title=SECTION_TITLE, **fields):
    section_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": title}).json()["id"]
    page.request.post(f"{hub.url}/api/reply", data={"doc": slug, "section_id": section_id, **fields})
    return section_id


def test_polish_plural_forms_for_days_ago_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    rendered = {count: page.evaluate("count => t('time.days_ago', { count })", count) for count in COUNTS}
    assert rendered == POLISH_DAYS_AGO_SAME_FORM_AFTER_ONE


def test_polish_plural_forms_for_metrics_errors_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    rendered = {count: page.evaluate("count => t('metrics.errors_title', { count })", count) for count in COUNTS}
    assert rendered == POLISH_ERRORS


def test_english_days_ago_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    rendered = {count: page.evaluate("count => t('time.days_ago', { count })", count) for count in COUNTS}
    assert rendered == ENGLISH_DAYS_AGO


def test_updated_ago_label_uses_the_language_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    script = "(ms) => updatedAgoLabel(new Date(Date.now() - ms).toISOString())"
    assert page.evaluate(script, 0) == "przed chwilą"
    assert page.evaluate(script, 5 * MS_PER_MINUTE) == "5 min temu"
    assert page.evaluate(script, 22 * MS_PER_DAY) == "22 dni temu"
    page.click(ENGLISH_BUTTON)
    assert page.evaluate(script, 0) == "just now"
    assert page.evaluate(script, 5 * MS_PER_MINUTE) == "5m ago"


def test_status_badges_follow_the_language_without_reload_adr_0054(hub, page, slug):
    add_section(page, hub, slug, discussion_status="agreed", implementation_status="queued")
    open_doc(hub, page, slug, "en")
    page.wait_for_selector(DETAILS)
    badge = "(key) => { const box = document.createElement('div'); box.innerHTML = statusBadge(DISCUSSION_STATUS, key); return box.textContent; }"
    assert page.locator(TOC_STATUS_CHIP).first.inner_text() == "Queued"
    assert page.evaluate(badge, "agreed") == "Agreed"
    page.click(POLISH_BUTTON)
    assert page.locator(TOC_STATUS_CHIP).first.inner_text() == "W kolejce"
    assert page.evaluate(badge, "agreed") == "Uzgodniono"


def test_agent_state_labels_exist_in_polish_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    labels = page.evaluate("Object.values(AGENT_STATE_LABELS).map(meta => t(meta.labelKey))")
    assert labels == ["agent otrzymał", "agent pracuje", "odpowiedziano"]


def test_silent_text_uses_the_language_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    assert page.evaluate("silentText(420)") == "brak sygnału od 7 min"
    assert page.evaluate("silentText(null)") == "brak sygnału"
    page.click(ENGLISH_BUTTON)
    assert page.evaluate("silentText(420)") == "silent for 7 min"


def test_failed_search_message_is_polish_adr_0054(hub, page, slug):
    page.route("**/api/history?*", lambda route: route.fulfill(status=SERVER_ERROR_STATUS, body="{}"))
    open_doc(hub, page, slug, "pl")
    page.fill(SEARCH_INPUT, "anything")
    page.wait_for_function(f"document.querySelector('{SEARCH_PANEL}').innerText.length > 0", timeout=WAIT_MS)
    assert page.locator(SEARCH_PANEL).inner_text() == "Wyszukiwanie nie powiodło się."


def fail_resolve(hub, page, slug, title, language):
    section_id = add_section(page, hub, slug, title=title)
    page.route("**/api/section/resolved", lambda route: route.fulfill(status=SERVER_ERROR_STATUS, body="{}"))
    open_doc(hub, page, slug, language)
    page.locator(f"details[data-collapse-id='{section_id}']").locator(RESOLVE_BUTTON).click()
    page.wait_for_function(f"document.querySelector('{SAVE_ERROR_TEXT}').innerText.length > 0", timeout=WAIT_MS)


def test_failed_resolve_message_is_polish_adr_0054(hub, page, slug):
    fail_resolve(hub, page, slug, SECTION_TITLE, "pl")
    assert page.locator(SAVE_ERROR_TEXT).inner_text() == f"Nie zapisano zmiany sekcji {SECTION_TITLE}. Sekcja jest taka jak wcześniej."


def test_failed_resolve_message_shows_a_hostile_title_as_text_adr_0054(hub, page, slug):
    fail_resolve(hub, page, slug, HOSTILE_MARKUP, "pl")
    assert page.locator(SAVE_ERROR_TEXT).inner_text() == f"Nie zapisano zmiany sekcji {HOSTILE_MARKUP}. Sekcja jest taka jak wcześniej."
    assert page.locator(f"{SAVE_ERROR} img").count() == 0
    assert page.evaluate("window.pwned") is None


def t_html_params(page, html_params):
    script = "([key, text, params]) => { MESSAGE_CATALOGS.en[key] = text; return tHtmlParams(key, params); }"
    return page.evaluate(script, [MARKUP_TEST_KEY, MARKUP_TEST_TEXT, html_params])


def test_thtmlparams_escapes_html_in_the_catalog_text_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert t_html_params(page, {"count": 3, "from": "F", "to": "T"}) == "&lt;b&gt;3&lt;/b&gt; F T"


def test_thtmlparams_keeps_dollar_patterns_literal_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert t_html_params(page, {"count": 1, "from": HOSTILE_DOLLARS, "to": "T"}) == f"&lt;b&gt;1&lt;/b&gt; {HOSTILE_DOLLARS} T"


def test_thtmlparams_does_not_expand_a_placeholder_inside_an_html_param_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert t_html_params(page, {"count": 1, "from": "{to}", "to": "<i>T</i>"}) == "&lt;b&gt;1&lt;/b&gt; {to} <i>T</i>"


def test_hostile_author_in_a_search_result_is_text_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    page.evaluate(
        "html => { const holder = document.createElement('div'); holder.id = 'hostile-result'; holder.innerHTML = html; document.body.append(holder); }",
        page.evaluate("author => searchMatchHtml({ kind: 'reply', snippet: 's', ts: new Date().toISOString(), author }, 0)", HOSTILE_MARKUP),
    )
    assert page.locator("#hostile-result img").count() == 0
    assert f"autor: {HOSTILE_MARKUP}" in page.locator("#hostile-result").inner_text()
    assert page.evaluate("window.pwned") is None


def test_not_sent_comment_status_and_actions_are_polish_adr_0054(hub, page, slug):
    page.route("**/api/comment", lambda route: route.abort())
    open_doc(hub, page, slug, "pl")
    page.locator(COMMENT_BOX).first.fill("hello")
    page.get_by_role("button", name=SEND_BUTTON_POLISH).first.click()
    page.wait_for_selector("[data-send-status=failed]", timeout=WAIT_MS)
    text = page.locator("[data-send-status=failed]").inner_text()
    assert "nie wysłano, ponowię próbę" in text
    assert "ponów teraz" in text
    assert "kopiuj tekst" in text


def send_comment(hub, page, slug, language, button):
    open_doc(hub, page, slug, language)
    page.locator(COMMENT_BOX).first.fill("hello")
    page.get_by_role("button", name=button).first.click()


def test_sending_comment_status_is_polish_adr_0054(hub, page, slug):
    page.route("**/api/comment", lambda route: None)
    send_comment(hub, page, slug, "pl", SEND_BUTTON_POLISH)
    page.wait_for_selector(SENDING, timeout=WAIT_MS)
    assert "wysyłanie…" in page.locator(SENDING).inner_text()


def test_sent_comment_status_is_polish_adr_0054(hub, page, slug):
    send_comment(hub, page, slug, "pl", SEND_BUTTON_POLISH)
    page.wait_for_selector(SENT, timeout=WAIT_MS)
    assert "wysłano, czeka na przeczytanie" in page.locator(SENT).inner_text()


def test_outbox_labels_stay_english_in_english_adr_0054(hub, page, slug):
    page.route("**/api/comment", lambda route: route.abort())
    send_comment(hub, page, slug, "en", SEND_BUTTON_ENGLISH)
    page.wait_for_selector(FAILED, timeout=WAIT_MS)
    text = page.locator(FAILED).inner_text()
    for label in ("not sent, will retry", "retry now", "copy text"):
        assert label in text


def test_sent_comment_status_is_english_adr_0054(hub, page, slug):
    send_comment(hub, page, slug, "en", SEND_BUTTON_ENGLISH)
    page.wait_for_selector(SENT, timeout=WAIT_MS)
    assert "sent, waiting for the agent to read it" in page.locator(SENT).inner_text()


def test_connecting_status_before_first_poll_is_polish_adr_0054(hub, page, slug):
    page.route("**/api/state*", lambda route: None)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', 'pl')")
    page.reload()
    page.wait_for_selector(POLISH_BUTTON)
    assert page.locator(STATUS_LINE).inner_text() == "łączenie…"


def test_history_headings_and_versions_follow_the_language_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    heading = page.evaluate(
        "historyDiffHtml([{index: 0, current: false, html: 'a'}, {index: 1, current: true, html: 'b'}], [0, 1])"
    )
    assert "Zmiany od <b>wersji 1</b> do <b>bieżącej</b>" in heading


def test_history_heading_between_two_past_versions_uses_the_genitive_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    heading = page.evaluate(
        "historyDiffHtml([{index: 0, current: false, html: 'a'}, {index: 1, current: false, html: 'b'}, "
        "{index: 2, current: true, html: 'c'}], [0, 1])"
    )
    assert "Zmiany od <b>wersji 1</b> do <b>wersji 2</b>" in heading


def test_english_history_heading_is_unchanged_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    heading = page.evaluate(
        "historyDiffHtml([{index: 0, current: false, html: 'a'}, {index: 1, current: true, html: 'b'}], [0, 1])"
    )
    assert "Changes from <b>Version 1</b> to <b>Current</b>" in heading


def test_change_diff_heading_uses_the_genitive_in_polish_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    heading = page.evaluate(
        "(() => { changeDiffOpen['t'] = true; return changeDiffHtml({id: 't', html: 'b', history: [{html: 'a'}]}); })()"
    )
    assert "Zmiany od <b>wersji 1</b> do <b>bieżącej</b>" in heading


def test_saving_tags_indicator_is_polish_adr_0054(hub, page, slug):
    section_id = add_section(page, hub, slug)
    page.route("**/api/tags", lambda route: None)
    open_doc(hub, page, slug, "pl")
    details = page.locator(f"details[data-collapse-id='{section_id}']")
    details.locator("button:has-text('+tag')").click()
    details.locator("form[id^='tag-editor-'] input").fill("alpha")
    details.locator("form[id^='tag-editor-'] button").first.click()
    page.wait_for_selector("text=zapisywanie…", timeout=WAIT_MS)
    page.click(ENGLISH_BUTTON)
    page.wait_for_selector("text=saving…", timeout=WAIT_MS)


def test_attach_errors_are_polish_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    message = page.evaluate("t('attach.images_only')")
    assert message == "obsługiwane są tylko obrazy"
    assert page.evaluate("t('attach.upload_failed', { status: 500 })") == "nie udało się wysłać pliku (500)"


def test_cache_title_refreshes_on_language_switch_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    page.evaluate(
        "renderTocMetrics({ agents: { a1: { metric_count: 0, errors: [] } } });"
        "lastMetrics = { agents: { a1: { metric_count: 0, errors: [] } } };"
        "lastSparklinePoints.a1 = [{ value: 3 }];"
        "renderCacheCreationSparkline('a1', lastSparklinePoints.a1);"
    )
    page.click(POLISH_BUTTON)
    assert "Tworzenie cache, ostatnia godzina" in page.locator(CACHE_TITLE).first.text_content()


def test_failed_search_message_follows_a_language_switch_adr_0054(hub, page, slug):
    page.route("**/api/history?*", lambda route: route.fulfill(status=SERVER_ERROR_STATUS, body="{}"))
    open_doc(hub, page, slug, "pl")
    page.fill(SEARCH_INPUT, "anything")
    page.wait_for_function(f"document.querySelector('{SEARCH_PANEL}').innerText.length > 0", timeout=WAIT_MS)
    page.click(ENGLISH_BUTTON)
    assert page.locator(SEARCH_PANEL).inner_text() == "Search failed."


def test_previous_versions_label_is_polish_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    assert page.evaluate("t('history.previous_versions', { count: 3 })") == "Poprzednie wersje (3)"
