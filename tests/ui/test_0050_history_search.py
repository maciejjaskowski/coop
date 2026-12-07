"""ADR 0050: thread search, history list and version diff, in a real browser."""

import json
import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

SHOTS_DIR = os.environ.get("HISTORY_SHOTS_DIR")
VIEWPORT = {"width": 1440, "height": 900}
SEARCH_RESULT_TIMEOUT_MS = 5000
POLL_WAIT_MS = 3000
SECTION_ID = "general"
HISTORY_ENTRIES = [
    {"html": "<p>The pricing model charges 9 EUR per seat.</p>", "ts": "2026-12-01T09:00:00Z", "author": "agent-alpha"},
    {"html": "<p>The pricing model charges 10 EUR per seat and includes chat support.</p>", "ts": "2026-12-02T10:30:00Z", "author": "agent-beta"},
]
SCRIPT_ENTRY = {"html": "<p>pre<script>window.__pwn=1</script>post</p>", "ts": "2026-12-02T12:00:00Z", "author": "agent-delta"}
CURRENT_HTML = "<p>The pricing model charges <b>12 EUR</b> per seat and includes email support.</p>"


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name))


@pytest.fixture
def viewport():
    return VIEWPORT


@pytest.fixture
def page(page, hub, tmp_path):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "History demo"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    section = state["sections"][0]
    section["html"] = CURRENT_HTML
    section["html_author"] = "agent-gamma"
    section["html_ts"] = "2026-12-03T08:15:00Z"
    section["history"] = HISTORY_ENTRIES + [SCRIPT_ENTRY]
    section["comments"] = [{"id": "c1", "text": "Why not a flat fee?", "ts": "2026-12-02T11:00:00Z"}]
    section["replies"] = [{"id": "r1", "text": "A flat fee hides seat growth.", "ts": "2026-12-02T11:05:00Z"}]
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("[data-section-id]")
    return page


def test_search_hit_in_previous_version_opens_its_details(page):
    page.keyboard.press("/")
    assert page.evaluate("document.activeElement.id") == "thread-search-input"
    page.fill("#thread-search-input", "9 EUR")
    result = page.locator("[data-search-result]").first
    result.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    assert "history" in result.inner_text().lower()
    assert "agent-alpha" in result.inner_text()
    shot(page, "after-search-results.png")
    result.click()
    details = page.locator("details[data-history-for]").first
    assert details.evaluate("el => el.open")
    assert page.locator("[data-version-index='0'].search-hit").count() == 1
    page.wait_for_timeout(POLL_WAIT_MS)
    assert details.evaluate("el => el.open"), "history details must stay open across the poll re-render"
    shot(page, "after-search-opened.png")


def test_search_comment_and_reply_are_highlighted(page):
    page.fill("#thread-search-input", "flat fee")
    page.locator("[data-search-result]").first.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    page.locator("[data-search-result]", has_text="reply").first.click()
    assert page.locator("[data-entry-id='r1'].search-hit").count() == 1


def test_escape_clears_search(page):
    page.fill("#thread-search-input", "pricing")
    page.locator("[data-search-result]").first.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    page.press("#thread-search-input", "Escape")
    assert page.input_value("#thread-search-input") == ""
    assert page.locator("#thread-search-results").is_hidden()


def test_diff_of_two_versions(page):
    page.locator("details[data-history-for] summary").first.click()
    page.locator("[data-version-index='0'] input[type=checkbox]").check()
    page.locator("[data-version-index='1'] input[type=checkbox]").check()
    diff = page.locator("[data-history-diff] .diff-view")
    assert "10" in diff.locator("ins").all_inner_texts()[0]
    assert "9" in diff.locator("del").all_inner_texts()[0]
    page.locator("[data-version-index='0'] button", has_text="compare with current").click()
    assert diff.locator("ins").count() >= 1
    assert "12" in " ".join(diff.locator("ins").all_inner_texts())
    shot(page, "after-history-diff.png")


def test_diff_escapes_markup(page):
    html = page.evaluate("renderDiff('<p>a</p>', '<p>a &lt;img src=x onerror=alert(1)&gt;</p>')")
    assert "<img" not in html
    assert "&lt;img" in html


def test_diff_marks_changes_without_colour(page):
    page.locator("details[data-history-for] summary").first.click()
    page.locator("[data-version-index='0'] button", has_text="compare with current").click()
    inserted = page.locator("[data-history-diff] .diff-view ins").first
    removed = page.locator("[data-history-diff] .diff-view del").first
    assert "underline" in inserted.evaluate("el => getComputedStyle(el).textDecorationLine")
    assert inserted.evaluate("el => getComputedStyle(el, '::before').content").strip('"').strip() == "+"
    assert "line-through" in removed.evaluate("el => getComputedStyle(el).textDecorationLine")
    assert removed.evaluate("el => getComputedStyle(el, '::before').content").strip('"').strip() == "-"


def test_times_are_formatted_with_iso_in_title(page):
    page.locator("details[data-history-for] summary").first.click()
    row = page.locator("[data-version-index='0']")
    assert "2026-12-01T09" not in row.inner_text()
    assert row.locator("time").get_attribute("title") == "2026-12-01T09:00:00Z"
    current = page.locator("[data-version-index='3']")
    assert "by agent-gamma" in current.inner_text()
    assert current.locator("time").count() == 1


def test_script_in_version_is_visible_as_text_in_preview_diff_and_search(page):
    page.locator("details[data-history-for] summary").first.click()
    preview = page.locator("[data-version-index='2']")
    assert "[script removed: window.__pwn=1]" in preview.inner_text()
    assert page.evaluate("window.__pwn") is None
    page.locator("[data-version-index='2'] input[type=checkbox]").check()
    page.locator("[data-version-index='3'] input[type=checkbox]").check()
    assert "[script removed: window.__pwn=1]" in page.locator("[data-history-diff] .diff-view").inner_text()
    page.fill("#thread-search-input", "pwn")
    result = page.locator("[data-search-result]").first
    result.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    assert "[script removed: window.__pwn=1]" in result.inner_text()


def test_keyboard_moves_from_search_box_to_result_to_hit(page):
    page.fill("#thread-search-input", "flat fee")
    page.locator("[data-search-result]").first.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    page.press("#thread-search-input", "ArrowDown")
    assert page.evaluate("document.activeElement.hasAttribute('data-search-result')")
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.hasAttribute('data-entry-id')")
