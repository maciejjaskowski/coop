"""ADR 0017 (amended): offline outbox and honest send status, in a real browser."""

import json

import pytest

from interactive_docs import storage
from seeding import COMMENT_BOX

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

SEND_BUTTON = "form button:has-text('Send')"
FAILED = "[data-send-status=failed]"
SENT = "[data-send-status=sent]"
BANNER_VISIBLE = "#offline-banner:not(.hidden)"
BANNER_HIDDEN = "#offline-banner.hidden"
WAIT_MS = 15000
FAST_RETRY_MS = 300


@pytest.fixture(autouse=True)
def fast_retry(monkeypatch):
    monkeypatch.setattr(storage, "OUTBOX", storage.OUTBOX.model_copy(update={"retry_base_ms": FAST_RETRY_MS}))


@pytest.fixture
def slug(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Outbox"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for()
    return created


def stored_texts(slug):
    comments_file = storage.DATA_DIR / slug / "comments.jsonl"
    if not comments_file.exists():
        return []
    return [json.loads(line)["text"] for line in comments_file.read_text(encoding="utf-8").splitlines()]


def test_hub_down_marks_comment_not_sent_with_banner_and_keeps_text_then_delivers_once(hub, page, slug):
    hub.stop()
    page.wait_for_selector(BANNER_VISIBLE, timeout=WAIT_MS)
    box = page.locator(COMMENT_BOX).first
    box.fill("written while offline")
    page.click(SEND_BUTTON)
    page.wait_for_selector(FAILED)

    assert box.input_value() == "written while offline"
    assert page.locator("text=sent, waiting for the agent to read it").count() == 0
    assert page.locator("button:has-text('retry now')").count() == 1
    assert page.locator("button:has-text('copy text')").count() == 1

    hub.start()
    page.wait_for_selector(SENT, timeout=WAIT_MS)
    page.wait_for_selector(BANNER_HIDDEN, state="attached", timeout=WAIT_MS)

    assert stored_texts(slug) == ["written while offline"]
    assert box.input_value() == ""


def test_unsent_comment_survives_reload_and_is_retried(hub, page, slug):
    page.route("**/api/comment", lambda route: route.abort())
    page.locator(COMMENT_BOX).first.fill("survives reload")
    page.click(SEND_BUTTON)
    page.wait_for_selector(FAILED)

    page.reload()
    page.wait_for_selector(FAILED, timeout=WAIT_MS)
    assert page.locator(FAILED).count() == 1

    page.unroute("**/api/comment")
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert stored_texts(slug) == ["survives reload"]
