"""ADR 0051: rendered markdown keeps tildes literal and never produces strikethrough."""

import json
import os
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

STRIKE_TEXT = "keep ~~struck~~ and ~single~ and ~~**bold**~~ tildes"
LITERAL_FRAGMENTS = ["~~struck~~", "~single~", "~~bold~~"]
TABLE_MD = "| h1 | h2 |\n| -- | -- |\n| c1 | c2 |"
TASKS_MD = "- [x] done\n- [ ] open"
CODE_MD = "`~~inline~~`\n\n```\n~~fenced~~\n```"
HOSTILE_MD = '~~<img src="data:image/png;base64,x" onerror="window.__pwn_strike=1">~~'
SHOTS_DIR = os.environ.get("STRIKE_SHOTS_DIR")
RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 300
VIEWPORTS = {"375": {"width": 375, "height": 800}, "1440": {"width": 1440, "height": 900}}
LANGUAGES = ["en", "pl"]
STRIKE_SELECTOR = "del, s, strike"
PINNED_MARKED_SRC = re.compile(r"/npm/marked@\d+\.\d+\.\d+/marked\.min\.js$")
SINGLE_AND_DOUBLE_MD = "~x~ and ~~y~~"


def seed(hub, tmp_path, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Strike"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    section = state["sections"][0]
    section["comments"] = [{"id": "c1", "text": STRIKE_TEXT, "ts": "2026-12-02T11:00:00Z"}]
    section["replies"] = [{"id": "r1", "text": STRIKE_TEXT, "ts": "2026-12-02T11:05:00Z"}]
    state_file.write_text(json.dumps(state))
    page.request.put(f"{hub.url}/api/shared-note", data={"doc": slug, "text": STRIKE_TEXT})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("[data-entry-id='r1']", timeout=RENDER_TIMEOUT_MS)
    return slug


def assert_literal_tildes(text):
    for fragment in LITERAL_FRAGMENTS:
        assert fragment in text, fragment


def test_comment_and_reply_keep_tildes_literal(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    for entry_id in ["c1", "r1"]:
        entry = page.locator(f"[data-entry-id='{entry_id}']")
        assert entry.locator(STRIKE_SELECTOR).count() == 0
        assert_literal_tildes(entry.inner_text())
        assert entry.locator("strong").inner_text() == "bold"


def test_shared_note_keeps_tildes_literal(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    html = page.evaluate("renderMarkdown(lastState.shared_note.text)")
    page.set_content(html)
    assert page.locator(STRIKE_SELECTOR).count() == 0
    assert_literal_tildes(page.inner_text("body"))


def test_tables_and_task_lists_still_render(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    page.set_content(page.evaluate("([t, k]) => renderMarkdown(t) + renderMarkdown(k)", [TABLE_MD, TASKS_MD]))
    assert page.locator("table td").count() == 2
    assert page.locator("input[type=checkbox]").count() == 2


def test_hostile_html_inside_tildes_is_still_sanitized(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    page.set_content(page.evaluate("t => renderMarkdown(t)", HOSTILE_MD))
    page.wait_for_timeout(SETTLE_MS)
    assert page.locator("[onerror]").count() == 0
    assert page.locator(STRIKE_SELECTOR).count() == 0
    assert page.evaluate("window.__pwn_strike") is None


def test_marked_is_pinned_to_one_version_so_no_old_signature_fallback_is_needed(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    sources = page.eval_on_selector_all("script[src*='marked']", "els => els.map(e => e.src)")
    assert len(sources) == 1
    assert PINNED_MARKED_SRC.search(sources[0])


def test_single_and_double_tildes_keep_their_own_delimiter(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    page.set_content(page.evaluate("t => renderMarkdown(t)", SINGLE_AND_DOUBLE_MD))
    assert page.locator(STRIKE_SELECTOR).count() == 0
    assert page.inner_text("body").strip() == SINGLE_AND_DOUBLE_MD


def test_collapsed_note_bar_keeps_tildes(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    assert_literal_tildes(page.locator("[data-pinned-note-line]").inner_text())


def test_tildes_inside_code_stay_code(hub, tmp_path, page):
    seed(hub, tmp_path, page)
    page.set_content(page.evaluate("t => renderMarkdown(t)", CODE_MD))
    assert page.locator(STRIKE_SELECTOR).count() == 0
    assert page.locator("code").first.inner_text() == "~~inline~~"
    assert "~~fenced~~" in page.locator("pre code").inner_text()


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("width", list(VIEWPORTS))
def test_strikethrough_screenshots(hub, tmp_path, page, language, width):
    page.add_init_script(f"localStorage.setItem('interactive-doc-lang', '{language}')")
    page.set_viewport_size(VIEWPORTS[width])
    seed(hub, tmp_path, page)
    assert page.locator("[data-entry-id='r1']").locator(STRIKE_SELECTOR).count() == 0
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.locator("[data-entry-id='r1']").scroll_into_view_if_needed()
        page.screenshot(path=str(Path(SHOTS_DIR) / f"reply-tildes-{language}-{width}.png"))
