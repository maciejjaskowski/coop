"""ADR 0017 (amended): a comment the hub accepted but the agent has not landed
survives a reload as one bubble with Send status sent, and is never shown twice
once it lands."""

import json

import pytest

from interactive_docs import storage
from interactive_docs.models import CommentEntry
from interactive_docs.storage import load_doc_state, write_doc_state
from seeding import COMMENT_BOX

pytestmark = pytest.mark.ui

SEND_BUTTON = "form button:has-text('Send')"
SENT = "[data-send-status=sent]"
BUBBLE = "div.border-l-2:has(time)"
WAIT_MS = 15000


@pytest.fixture
def slug(hub, page, sensitive_mode_off):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Sent reload"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for()
    return created


def send_and_wait_until_sent(page, text):
    page.locator(COMMENT_BOX).first.fill(text)
    page.click(SEND_BUTTON)
    page.wait_for_selector(SENT)


def land_comment(slug):
    posted = json.loads((storage.DATA_DIR / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()[0])
    state = load_doc_state(slug)
    state.sections[0].comments.append(CommentEntry(id=posted["id"], text=posted["text"], ts=posted["ts"]))
    state.version += 1
    write_doc_state(slug, state)


def test_sent_not_landed_comment_is_shown_once_with_sent_status_after_reload(page, slug):
    send_and_wait_until_sent(page, "reached the server")

    page.reload()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert page.locator(BUBBLE).count() == 1
    assert page.locator(SENT).count() == 1
    assert "reached the server" in page.locator(BUBBLE).first.inner_text()


def test_sent_comment_stays_after_second_reload_and_is_not_posted_again(page, slug):
    send_and_wait_until_sent(page, "reload twice")

    page.reload()
    page.wait_for_selector(SENT, timeout=WAIT_MS)
    page.reload()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert page.locator(BUBBLE).count() == 1
    lines = (storage.DATA_DIR / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1


def test_landed_comment_after_reload_is_shown_once_and_not_pending(page, slug):
    send_and_wait_until_sent(page, "lands later")
    page.reload()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    land_comment(slug)
    page.wait_for_selector(SENT, state="detached", timeout=WAIT_MS)

    assert page.locator(BUBBLE).count() == 1
    page.reload()
    page.locator(COMMENT_BOX).first.wait_for()
    page.wait_for_selector(BUBBLE)
    assert page.locator(BUBBLE).count() == 1
    assert page.locator(SENT).count() == 0
