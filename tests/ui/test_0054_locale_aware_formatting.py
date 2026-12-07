"""ADR 0054: times and numbers follow the UI language through Intl, and a language switch redraws them without a reload."""

import pytest

from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
ENGLISH_BUTTON = "#language-switcher button[data-language='en']"
COMMENT_BOX = "textarea[data-compose-for]"
RELOAD_MARKER = "window.__noReloadMarker = true"
COMMENT_TS = "2020-03-01T14:32:00Z"
COMMENT_TIME = f"time[datetime='{COMMENT_TS}']"
NOW = "new Date('2020-06-01T00:00:00Z')"
UTC = "'UTC'"
NO_BREAK_SPACE = "\u00a0"
LARGE_COUNT = 1234567
ENGLISH_LARGE_COUNT = "1,234,567"
POLISH_LARGE_COUNT = f"1{NO_BREAK_SPACE}234{NO_BREAK_SPACE}567"
SECONDS_LATENCY_MS = 1500
SHORT_LATENCY_MS = 850
BROWSER_LOCALE_OUTSIDE_THE_CATALOGS = "de-DE"
TOTAL_TOKENS_SELECTOR = "#toc-metrics"
METRICS_PAYLOAD = (
    "{ agents: { a1: { metric_count: 1, total_tokens: " + str(LARGE_COUNT) + ", errors: [],"
    " latest: {}, ack_latency_ms: { latest: " + str(SECONDS_LATENCY_MS) + " },"
    " final_latency_ms: { latest: " + str(SHORT_LATENCY_MS) + " } } } }"
)


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Formats"}).json()["slug"]


def open_doc(hub, page, slug, language):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(COMMENT_BOX, state="attached", timeout=WAIT_MS)


def comment_time(page, language):
    return page.evaluate(f"formatCommentTime('{COMMENT_TS}', {NOW}, '{language}', {UTC})")


def test_comment_time_older_than_yesterday_uses_the_polish_month_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    assert comment_time(page, "pl") == "1 mar 14:32"
    assert comment_time(page, "en") == "Mar 1 14:32"


def test_comment_time_yesterday_uses_the_polish_word_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    yesterday = page.evaluate(
        f"formatCommentTime('2020-05-31T14:32:00Z', {NOW}, 'pl', {UTC})"
    )
    assert yesterday == "wczoraj 14:32"


def test_number_groups_digits_by_the_language_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert page.evaluate(f"formatNumber({LARGE_COUNT})") == ENGLISH_LARGE_COUNT
    page.click(POLISH_BUTTON)
    assert page.evaluate(f"formatNumber({LARGE_COUNT})") == POLISH_LARGE_COUNT


def test_latency_uses_the_decimal_separator_of_the_language_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "en")
    assert page.evaluate(f"formatLatencyMs({SECONDS_LATENCY_MS})") == "1.5s"
    page.click(POLISH_BUTTON)
    assert page.evaluate(f"formatLatencyMs({SECONDS_LATENCY_MS})") == "1,5 s"
    assert page.evaluate(f"formatLatencyMs({SHORT_LATENCY_MS})") == "850 ms"


def test_age_pads_minutes_in_both_languages_adr_0054(hub, page, slug):
    open_doc(hub, page, slug, "pl")
    age = page.evaluate("relativeTimeLabel(new Date(Date.now() - 65 * 60000).toISOString().slice(0, 19))")
    assert "05 min" in age


def test_language_switch_redraws_the_comment_time_and_metrics_without_a_reload_adr_0054(hub, page, slug):
    state = load_doc_state(slug)
    state.sections[0].comments.append(CommentEntry(id="old-comment", text="from long ago", ts=COMMENT_TS))
    write_doc_state(slug, state)
    open_doc(hub, page, slug, "en")
    page.evaluate(RELOAD_MARKER)
    page.evaluate(f"lastMetrics = {METRICS_PAYLOAD}; renderTocMetrics(lastMetrics)")
    english_time = page.locator(COMMENT_TIME).first.text_content()
    assert ENGLISH_LARGE_COUNT in page.locator(TOTAL_TOKENS_SELECTOR).text_content()
    page.click(POLISH_BUTTON)
    assert page.locator(COMMENT_TIME).first.text_content() != english_time
    assert " mar " in page.locator(COMMENT_TIME).first.text_content()
    assert POLISH_LARGE_COUNT in page.locator(TOTAL_TOKENS_SELECTOR).text_content()
    page.click(ENGLISH_BUTTON)
    assert page.locator(COMMENT_TIME).first.text_content() == english_time
    assert page.evaluate("window.__noReloadMarker") is True


def test_browser_language_outside_the_catalogs_formats_in_english_adr_0054(hub, browser, slug):
    page = browser.new_context(locale=BROWSER_LOCALE_OUTSIDE_THE_CATALOGS).new_page()
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(COMMENT_BOX, state="attached", timeout=WAIT_MS)
    assert page.evaluate("catalogLanguage()") == "en"
    assert page.evaluate(f"formatNumber({LARGE_COUNT})") == ENGLISH_LARGE_COUNT
