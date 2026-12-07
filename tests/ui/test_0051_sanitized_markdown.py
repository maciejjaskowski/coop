"""ADR 0051: rendered markdown and version previews never execute markup, in a real browser."""

import json
import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

LIVE_SECTION_FLAG = "__live_section_ran"
CLOBBER_ID = "clobberTarget"
JAVASCRIPT_LINK_TEXT = "[docs](javascript:window.__pwn_href=1) and the tail text"
SHOTS_DIR = os.environ.get("SANITIZE_SHOTS_DIR")
SCRIPT_FLAG = "__pwn_script"
ONERROR_FLAG = "__pwn_onerror"
HREF_FLAG = "__pwn_href"
CLOSE_VARIANT_FLAG = "__pwn_close_variant"
VERSION_FLAG = "__pwn_version"
SNIPPET_FLAG = "__pwn_snippet"
TITLE_FLAG = "__pwn_title"
BROKEN_IMAGE = "data:image/png;base64,broken"
RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 500
SEARCH_RESULT_TIMEOUT_MS = 5000
HOSTILE_TEXT = (
    f"before<script>window.{SCRIPT_FLAG}=1</script>"
    f'<img src="{BROKEN_IMAGE}" onerror="window.{ONERROR_FLAG}=1">'
    f'[link](javascript:window.{HREF_FLAG}=1) '
    f"<script >window.{CLOSE_VARIANT_FLAG}=1</script >after"
)
HOSTILE_VERSION_HTML = (
    f"<p>old<script>window.{VERSION_FLAG}=1</script >"
    f'<img src="{BROKEN_IMAGE}" onerror="window.{VERSION_FLAG}=2">'
    f'<a href="javascript:window.{VERSION_FLAG}=3">x</a></p>'
)
HOSTILE_SNIPPET_HTML = f'<p>needle <img src="{BROKEN_IMAGE}" onerror="window.{SNIPPET_FLAG}=1"></p>'
MARKDOWN_TEXT = "**bold** and `code`\n\n- first\n- second\n\n[site](https://example.com/x)\n\n![pic](https://example.com/p.png)"
FLAGS = [SCRIPT_FLAG, ONERROR_FLAG, HREF_FLAG, CLOSE_VARIANT_FLAG, VERSION_FLAG, SNIPPET_FLAG, TITLE_FLAG]


def seed(hub, tmp_path, page, comment_text, reply_text, history, section_html="<p>current</p>"):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Sanitizer"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    section = state["sections"][0]
    section["html"] = section_html
    section["history"] = history
    section["comments"] = [{"id": "c1", "text": comment_text, "ts": "2026-12-02T11:00:00Z"}]
    section["replies"] = [{"id": "r1", "text": reply_text, "ts": "2026-12-02T11:05:00Z"}]
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("[data-entry-id='r1']", timeout=RENDER_TIMEOUT_MS)
    return page


def assert_nothing_executed(page):
    page.wait_for_timeout(SETTLE_MS)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag


def test_hostile_comment_and_reply_do_not_execute(hub, tmp_path, page):
    seed(hub, tmp_path, page, HOSTILE_TEXT, HOSTILE_TEXT, [])
    assert_nothing_executed(page)
    reply = page.locator("[data-entry-id='r1']")
    assert "before" in reply.inner_text() and "after" in reply.inner_text()
    assert reply.locator("script").count() == 0
    assert reply.locator("[onerror]").count() == 0
    assert reply.locator("a[href^='javascript']").count() == 0


def test_hostile_section_versions_do_not_execute(hub, tmp_path, page):
    history = [{"html": HOSTILE_VERSION_HTML, "ts": "2026-12-01T09:00:00Z", "author": "agent-alpha"}]
    seed(hub, tmp_path, page, "hi", "ho", history)
    page.locator("details[data-history-for] > summary").first.click()
    page.wait_for_selector("[data-version-index='0']", timeout=RENDER_TIMEOUT_MS)
    body = page.locator("[data-version-index='0']")
    assert "script removed" in body.inner_text()
    assert body.locator("[onerror]").count() == 0
    assert body.locator("a[href^='javascript']").count() == 0
    assert_nothing_executed(page)


def test_hostile_version_in_search_result_does_not_execute(hub, tmp_path, page):
    history = [{"html": HOSTILE_SNIPPET_HTML, "ts": "2026-12-01T09:00:00Z", "author": "agent-alpha"}]
    seed(hub, tmp_path, page, "hi", "ho", history)
    page.fill("#thread-search-input", "needle")
    page.locator("[data-search-result]").first.wait_for(timeout=SEARCH_RESULT_TIMEOUT_MS)
    assert page.locator("[data-search-result] img").count() == 0
    assert_nothing_executed(page)


def test_normal_markdown_still_renders(hub, tmp_path, page):
    seed(hub, tmp_path, page, MARKDOWN_TEXT, MARKDOWN_TEXT, [])
    reply = page.locator("[data-entry-id='r1']")
    assert reply.locator("strong").inner_text() == "bold"
    assert reply.locator("code").first.inner_text() == "code"
    assert reply.locator("li").count() == 2
    assert reply.locator("a[href='https://example.com/x']").count() == 1
    assert reply.locator("img[src='https://example.com/p.png']").count() == 1


def test_sanitized_thread_screenshot(hub, tmp_path, page):
    history = [{"html": HOSTILE_VERSION_HTML, "ts": "2026-12-01T09:00:00Z", "author": "agent-alpha"}]
    seed(hub, tmp_path, page, HOSTILE_TEXT, MARKDOWN_TEXT, history)
    page.locator("details[data-history-for] > summary").first.click()
    page.wait_for_selector("[data-version-index='0']", timeout=RENDER_TIMEOUT_MS)
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / "after-sanitized-thread.png"))


def test_live_section_html_script_still_runs(hub, tmp_path, page):
    live_html = f"<p>chart</p><script>window.{LIVE_SECTION_FLAG}=1</script>"
    seed(hub, tmp_path, page, "hi", "ho", [], section_html=live_html)
    page.wait_for_function(f"window.{LIVE_SECTION_FLAG} === 1", timeout=RENDER_TIMEOUT_MS)


def test_named_properties_cannot_clobber_window(hub, tmp_path, page):
    seed(hub, tmp_path, page, f'<a id="{CLOBBER_ID}" name="{CLOBBER_ID}">x</a>', "ho", [])
    assert page.evaluate(f"window.{CLOBBER_ID}") is None


def test_unsafe_link_keeps_following_text(hub, tmp_path, page):
    seed(hub, tmp_path, page, "hi", JAVASCRIPT_LINK_TEXT, [])
    reply = page.locator("[data-entry-id='r1']")
    assert "and the tail text" in reply.inner_text()
    assert reply.locator("a[href^='javascript']").count() == 0


def test_hostile_doc_title_shows_as_text_and_runs_nothing(hub, page):
    hostile_title = f'<img src="{BROKEN_IMAGE}" onerror="window.{TITLE_FLAG}=1">'
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": hostile_title}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("h1", timeout=RENDER_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    assert page.evaluate(f"window.{TITLE_FLAG}") is None
    assert page.locator("h1").inner_text() == hostile_title
    assert page.title() == hostile_title
    assert page.locator("h1 img").count() == 0


def test_title_with_ampersand_and_quotes_shows_correctly(hub, page):
    title = "Tom & \"Jerry\" 'plan'"
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": title}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("h1", timeout=RENDER_TIMEOUT_MS)
    assert page.locator("h1").inner_text() == title
    assert page.title() == title
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / "after-normal-title.png"))
