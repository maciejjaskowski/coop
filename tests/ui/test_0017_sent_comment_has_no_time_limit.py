"""ADR 0017 (amendment: no time limit for sent): a comment with Send status sent
stays sent, however old, until the agent reads it. It has no stale label, no
retry and no discard."""

import json
import time

import pytest

from interactive_docs import storage
from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state
from seeding import COMMENT_BOX

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

SEND_BUTTON = "form button:has-text('Send')"
SENT = "[data-send-status=sent]"
STALE = "[data-send-status=stale]"
BUBBLE = "div.border-l-2:has(time)"
ACTION_BUTTONS = f"{BUBBLE} button:has-text('retry'), {BUBBLE} button:has-text('discard')"
WAIT_MS = 15000
MS_PER_SECOND = 1000
MS_PER_DAY = 86400000
ONE_YEAR_AGO_MS = 365 * MS_PER_DAY
SEEDED_ID = "seeded-1"
SECTION_ID_ATTRIBUTE = "data-compose-for"
STALE_WORDING = "not read by the agent yet"
SENT_WORDING = "waiting for the agent to read it"
SENT_LABEL = f"{SENT} span:has-text('{SENT_WORDING}')"
MIN_TEXT_CONTRAST = 4.5
MAX_CHANNEL = 255


@pytest.fixture
def slug(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Sent"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for()
    return created


def comment_lines(slug):
    comments_file = storage.DATA_DIR / slug / "comments.jsonl"
    if not comments_file.exists():
        return []
    return comments_file.read_text(encoding="utf-8").splitlines()


def seed_sent_entry(page, slug, text, age_ms):
    section_id = page.locator(COMMENT_BOX).first.get_attribute(SECTION_ID_ATTRIBUTE)
    sent_at = int(time.time() * MS_PER_SECOND) - age_ms
    entry = {"id": SEEDED_ID, "sectionId": section_id, "text": text, "ts": "2026-01-01T10:00:00Z", "sentAt": sent_at, "status": "sent"}
    key = f"{storage.OUTBOX.storage_key_prefix}:{slug}"
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [key, json.dumps([entry])])
    page.reload()
    page.locator(COMMENT_BOX).first.wait_for()


def test_old_sent_entry_stays_sent_without_stale_label_or_actions(page, slug):
    seed_sent_entry(page, slug, "never read", ONE_YEAR_AGO_MS)

    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert page.locator(STALE).count() == 0
    assert "never read" in page.locator(BUBBLE).first.inner_text()
    assert SENT_WORDING in page.locator(BUBBLE).first.inner_text()
    assert STALE_WORDING not in page.locator("body").inner_text()
    assert page.locator(ACTION_BUTTONS).count() == 0
    assert comment_lines(slug) == []


def test_old_sent_entry_survives_reload_and_nothing_is_posted(page, slug):
    seed_sent_entry(page, slug, "still waiting", ONE_YEAR_AGO_MS)
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    page.reload()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert page.locator(BUBBLE).count() == 1
    assert page.locator(STALE).count() == 0
    assert comment_lines(slug) == []


def test_old_sent_entry_is_removed_when_it_lands_in_state(page, slug):
    seed_sent_entry(page, slug, "late read", ONE_YEAR_AGO_MS)
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    state = load_doc_state(slug)
    state.sections[0].comments.append(CommentEntry(id=SEEDED_ID, text="late read", ts="2026-01-01T10:00:00Z"))
    state.version += 1
    write_doc_state(slug, state)
    page.wait_for_selector(SENT, state="detached", timeout=WAIT_MS)

    assert page.locator(BUBBLE).count() == 1


def test_fresh_sent_comment_shows_sent_and_stores_no_send_time(page, slug):
    page.locator(COMMENT_BOX).first.fill("fresh")
    page.click(SEND_BUTTON)
    page.wait_for_selector(SENT)

    key = f"{storage.OUTBOX.storage_key_prefix}:{slug}"
    stored = json.loads(page.evaluate("key => localStorage.getItem(key)", key))

    assert "sentAt" not in stored[0]
    assert stored[0]["status"] == "sent"


LABEL_COLOUR_AND_OPACITY = """element => {
  let opacity = 1;
  for (let node = element; node; node = node.parentElement) opacity *= Number(getComputedStyle(node).opacity);
  return {colour: getComputedStyle(element).color.match(/[\\d.]+/g).slice(0, 3).map(Number), opacity};
}"""


def linear(channel):
    value = channel / MAX_CHANNEL
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    red, green, blue = (linear(channel) for channel in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


@pytest.mark.parametrize("width", [375, 1440])
def test_sent_label_has_text_contrast_on_white(page, slug, width):
    page.set_viewport_size({"width": width, "height": 900})
    seed_sent_entry(page, slug, "readable", ONE_YEAR_AGO_MS)
    page.wait_for_selector(SENT_LABEL, timeout=WAIT_MS)
    measured = page.locator(SENT_LABEL).evaluate(LABEL_COLOUR_AND_OPACITY)
    shown = [measured["opacity"] * channel + (1 - measured["opacity"]) * MAX_CHANNEL for channel in measured["colour"]]
    ratio = (luminance([MAX_CHANNEL] * 3) + 0.05) / (luminance(shown) + 0.05)

    assert ratio >= MIN_TEXT_CONTRAST
