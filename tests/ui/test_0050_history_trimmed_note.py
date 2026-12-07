"""ADR 0050: the history view says when older versions may have been removed, in a real browser."""

import json
import os
from pathlib import Path

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

SHOTS_DIR = os.environ.get("HISTORY_SHOTS_DIR")
KEPT_VERSIONS = 3
LIMIT_REACHED = KEPT_VERSIONS
LIMIT_NOT_REACHED = KEPT_VERSIONS + 1
UNLIMITED = 0
NOTE = "[data-history-trimmed-note]"
NOTE_WAIT_MS = 3000
VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 375, "height": 800}}


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name))


def open_history(hub, page, tmp_path, limit, monkeypatch):
    monkeypatch.setattr(storage, "HISTORY", storage.HISTORY.model_copy(update={"max_entries": limit}))
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Trimmed demo"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    section = state["sections"][0]
    section["html"] = "<p>current</p>"
    section["history"] = [{"html": f"<p>old {n}</p>", "ts": "2026-12-01T09:00:00Z"} for n in range(KEPT_VERSIONS)]
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("details[data-history-for]")
    page.locator("details[data-history-for] summary").first.click()


@pytest.fixture(params=list(VIEWPORTS))
def viewport(request):
    return VIEWPORTS[request.param]


def test_note_shows_when_kept_versions_reach_the_limit(hub, page, tmp_path, monkeypatch):
    open_history(hub, page, tmp_path, LIMIT_REACHED, monkeypatch)
    page.locator(NOTE).wait_for(timeout=NOTE_WAIT_MS)
    assert "older versions may have been removed" in page.locator(NOTE).inner_text().lower()
    shot(page, f"note-shown-{page.viewport_size['width']}.png")


def test_note_hidden_below_the_limit(hub, page, tmp_path, monkeypatch):
    open_history(hub, page, tmp_path, LIMIT_NOT_REACHED, monkeypatch)
    page.wait_for_function("historyLimit.value !== null", timeout=NOTE_WAIT_MS)
    assert page.locator(NOTE).count() == 0
    shot(page, f"note-hidden-{page.viewport_size['width']}.png")


def test_note_hidden_when_unlimited(hub, page, tmp_path, monkeypatch):
    open_history(hub, page, tmp_path, UNLIMITED, monkeypatch)
    page.wait_for_function("historyLimit.value !== null", timeout=NOTE_WAIT_MS)
    assert page.locator(NOTE).count() == 0
