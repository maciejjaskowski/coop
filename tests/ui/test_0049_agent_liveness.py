"""ADR 0049: silent agent and per-comment Agent state, in a real browser."""

import json
from datetime import datetime, timedelta, timezone
import time

import pytest

from interactive_docs import storage
from seeding import COMMENT_BOX

pytestmark = pytest.mark.ui

SEND_BUTTON = "form button:has-text('Send')"
AGENT_STATE = ".agent-comment-state"
SILENT_LISTENER = ".doc-listener[data-silent=true]"
SILENT_MARK = ".agent-silent-status"
AGENT_ID = "agent-one"
SECTION_ID = "general"
SILENCE_TIMEOUT_SECONDS = 120
SILENT_FOR_SECONDS = 7 * 60
WAIT_MS = 15000
START = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


class FakeClock:
    def __init__(self):
        self.current = START

    def advance(self, seconds):
        self.current += timedelta(seconds=seconds)

    def __call__(self):
        return self.current


@pytest.fixture(autouse=True)
def short_silence_timeout(monkeypatch):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)


@pytest.fixture
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr(storage, "utc_now", fake)
    return fake


@pytest.fixture
def slug(hub, page, clock):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Liveness"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": AGENT_ID})
    return created


def send_comment_and_land(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(COMMENT_BOX).first.fill("please review")
    page.click(SEND_BUTTON)
    comments_file = storage.DATA_DIR / slug / "comments.jsonl"
    deadline = time.monotonic() + WAIT_MS / 1000
    while not comments_file.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    comment_id = json.loads(comments_file.read_text(encoding="utf-8").splitlines()[-1])["id"]
    page.request.post(
        f"{hub.url}/api/comment/land", data={"doc": slug, "section_id": SECTION_ID, "comment_id": comment_id}
    )
    return comment_id


def test_comment_shows_agent_state_received_then_working_then_answered(hub, page, slug):
    comment_id = send_comment_and_land(hub, page, slug)
    page.reload()
    page.wait_for_selector(f"{AGENT_STATE}[data-comment-state=received]", timeout=WAIT_MS)
    assert page.locator(AGENT_STATE).first.inner_text() == "agent received"

    for comment_state, label in (("working", "agent working"), ("answered", "answered")):
        page.request.post(
            f"{hub.url}/api/reply",
            data={"doc": slug, "section_id": SECTION_ID, "comment_id": comment_id, "comment_state": comment_state},
        )
        page.wait_for_selector(f"{AGENT_STATE}[data-comment-state={comment_state}]", timeout=WAIT_MS)
        assert page.locator(AGENT_STATE).first.inner_text() == label


def test_silent_agent_is_grey_with_minutes_and_in_progress_mark_is_replaced(hub, page, slug, clock):
    page.request.post(
        f"{hub.url}/api/reply",
        data={"doc": slug, "section_id": SECTION_ID, "implementation_status": "in_progress"},
    )
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(f".doc-listener[data-agent={AGENT_ID}]", timeout=WAIT_MS)
    assert page.locator(SILENT_LISTENER).count() == 0
    assert page.locator(SILENT_MARK).count() == 0

    clock.advance(SILENT_FOR_SECONDS)
    page.wait_for_selector(SILENT_LISTENER, timeout=WAIT_MS)
    assert page.locator(SILENT_LISTENER).first.inner_text() == f"{AGENT_ID} - silent for 7 min"
    assert "text-slate-500" in page.locator(SILENT_LISTENER).first.get_attribute("class")
    page.wait_for_selector(SILENT_MARK, timeout=WAIT_MS)
    assert "agent silent for 7 min" in page.locator(SILENT_MARK).first.inner_text()

    page.request.post(f"{hub.url}/api/heartbeat", data={"doc": slug, "agent_id": AGENT_ID})
    page.wait_for_selector(SILENT_LISTENER, state="detached", timeout=WAIT_MS)
    assert page.locator(SILENT_MARK).count() == 0


def test_home_page_shows_silent_agent(hub, page, slug, clock):
    clock.advance(SILENT_FOR_SECONDS)
    page.goto(hub.url)
    page.wait_for_selector(f".doc-listener[data-silent=true][data-agent={AGENT_ID}]", timeout=WAIT_MS)
    assert "silent for 7 min" in page.locator(SILENT_LISTENER).first.inner_text()
