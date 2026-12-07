"""ADR 0017: a pending (optimistic) comment and its confirmed form render the
same: line breaks kept, time short and local, ISO value only in the tooltip.

Needs Playwright and a Chrome channel; skipped when Playwright is missing.
"""

import json
import re

import pytest

from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state
from seeding import COMMENT_BOX

pytestmark = pytest.mark.ui

ISO_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}T")
THREE_LINES = "first line\nsecond line\nthird line"
FIXED_NOW = "2026-03-10T12:00:00Z"
VIEWPORT = {"width": 1440, "height": 900}


@pytest.fixture
def viewport():
    return VIEWPORT


@pytest.fixture
def doc_page(page, hub, client):
    slug = client.post("/api/docs", json={"title": "Time Doc"}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(COMMENT_BOX)
    return page


def test_time_formatter_uses_fixed_clock_zone_and_locale(doc_page):
    def fmt(iso, locale, zone):
        return doc_page.evaluate(
            "([iso, now, locale, zone]) => formatCommentTime(iso, new Date(now), locale, zone)",
            [iso, FIXED_NOW, locale, zone],
        )

    assert fmt("2026-03-10T09:32:00Z", "en", "Europe/Warsaw") == "10:32"
    assert fmt("2026-03-09T09:32:00Z", "en", "Europe/Warsaw") == "yesterday 10:32"
    assert fmt("2026-03-09T09:32:00Z", "pl", "Europe/Warsaw") == "wczoraj 10:32"
    assert fmt("2026-03-01T09:32:00Z", "en", "Europe/Warsaw") == "Mar 1 10:32"
    assert fmt("not a date", "en", "UTC") == "not a date"


def test_pending_and_confirmed_comment_keep_line_breaks_and_short_time(doc_page, client):
    doc_page.fill(COMMENT_BOX, THREE_LINES)
    doc_page.press(COMMENT_BOX, "Control+Enter")
    bubble = doc_page.locator("div.border-amber-300 .prose").first
    bubble.wait_for()
    assert bubble.evaluate("el => el.querySelectorAll('br').length") == 2
    time_element = doc_page.locator("div.border-amber-300 time").first
    assert not ISO_PATTERN.search(time_element.inner_text())
    assert ISO_PATTERN.search(time_element.get_attribute("title"))


def test_confirmed_bubble_renders_like_pending_one(doc_page, data_dir):
    slug = doc_page.url.split("/")[-2]
    doc_page.fill(COMMENT_BOX, THREE_LINES)
    doc_page.press(COMMENT_BOX, "Control+Enter")
    doc_page.locator("div.border-amber-300 .prose").first.wait_for()
    posted = json.loads((data_dir / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()[0])
    state = load_doc_state(slug)
    state.sections[0].comments.append(CommentEntry(id=posted["id"], text=posted["text"], ts=posted["ts"]))
    state.version += 1
    write_doc_state(slug, state)
    doc_page.wait_for_selector("div.border-amber-300", state="detached")
    bubble = doc_page.locator("div.border-l-2", has=doc_page.locator("time")).first
    assert bubble.locator(".prose br").count() == 2
    assert not ISO_PATTERN.search(bubble.locator("time").inner_text())
    assert ISO_PATTERN.search(bubble.locator("time").get_attribute("title"))
