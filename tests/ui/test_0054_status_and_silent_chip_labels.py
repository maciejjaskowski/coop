"""ADR 0054: the status and silent chips in the contents panel and the section header follow the UI language and redraw on a switch."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from interactive_docs import storage

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
AGENT_ID = "agent-one"
SECTION_ID = "general"
SILENCE_TIMEOUT_SECONDS = 120
SILENT_FOR_SECONDS = 7 * 60
START = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
SECTION = "details[data-collapse-id]"
TOC_CHIP = "#toc span.toc-chip"
TOC_SILENT_CHIP = "#toc .toc-silent-status"
HEADER_SILENT_CHIP = "details[data-collapse-id] .agent-silent-status"
HEADER_CHIP = "details[data-collapse-id] span.rounded-full"
DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 375, "height": 800}
SCREENSHOT_DIR = Path(__file__).resolve().parents[2] / "tasks" / "review" / "localize-status-and-silent-chip-labels" / "screenshots"
FINISHED = {"en": "Finished", "pl": "Zakończono"}
QUEUED = {"en": "Queued", "pl": "W kolejce"}
NOT_STARTED = {"en": "Not started", "pl": "Nie rozpoczęto"}
IN_PROGRESS = {"en": "In progress", "pl": "W toku"}
STATUS_LABELS = {"not_started": NOT_STARTED, "queued": QUEUED, "in_progress": IN_PROGRESS, "finished": FINISHED}
SILENT = {"en": "agent silent for 7 min", "pl": "agent: brak sygnału od 7 min"}
OTHER = {"en": "pl", "pl": "en"}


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
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Chips"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": AGENT_ID})
    return created


def open_doc(hub, page, slug, language):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(SECTION, state="attached", timeout=WAIT_MS)


def set_status(hub, page, slug, status):
    page.request.post(
        f"{hub.url}/api/reply", data={"doc": slug, "section_id": SECTION_ID, "implementation_status": status}
    )


def texts(page, selector):
    return [text.strip() for text in page.locator(selector).all_inner_texts()]


def screenshot(page, language, width):
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SCREENSHOT_DIR / f"chips-{language}-{width}.png"))


@pytest.mark.parametrize("language", ["en", "pl"])
@pytest.mark.parametrize("status", list(STATUS_LABELS))
def test_status_chips_come_from_the_catalog_adr_0054(hub, page, slug, language, status):
    labels = STATUS_LABELS[status]
    set_status(hub, page, slug, status)
    open_doc(hub, page, slug, language)
    page.wait_for_selector(TOC_CHIP, timeout=WAIT_MS)
    assert labels[language] in texts(page, TOC_CHIP)
    assert labels[language] in texts(page, HEADER_CHIP)


@pytest.mark.parametrize("language", ["en", "pl"])
def test_switching_language_redraws_status_chips_adr_0054(hub, page, slug, language):
    set_status(hub, page, slug, "finished")
    open_doc(hub, page, slug, language)
    page.wait_for_selector(TOC_CHIP, timeout=WAIT_MS)
    page.click(f"#language-switcher button[data-language='{OTHER[language]}']")
    assert FINISHED[OTHER[language]] in texts(page, TOC_CHIP)
    assert FINISHED[OTHER[language]] in texts(page, HEADER_CHIP)
    assert FINISHED[language] not in texts(page, TOC_CHIP)
    assert FINISHED[language] not in texts(page, HEADER_CHIP)


@pytest.mark.parametrize("language", ["en", "pl"])
def test_silent_chips_come_from_the_catalog_adr_0054(hub, page, slug, clock, language):
    set_status(hub, page, slug, "in_progress")
    open_doc(hub, page, slug, language)
    page.wait_for_selector(f".doc-listener[data-agent={AGENT_ID}]", timeout=WAIT_MS)
    clock.advance(SILENT_FOR_SECONDS)
    page.wait_for_selector(HEADER_SILENT_CHIP, timeout=WAIT_MS)
    page.wait_for_selector(TOC_SILENT_CHIP, timeout=WAIT_MS)
    assert texts(page, HEADER_SILENT_CHIP) == [SILENT[language]]
    assert texts(page, TOC_SILENT_CHIP) == [SILENT[language]]


@pytest.mark.parametrize("language", ["en", "pl"])
def test_switching_language_redraws_silent_chips_adr_0054(hub, page, slug, clock, language):
    set_status(hub, page, slug, "in_progress")
    open_doc(hub, page, slug, language)
    page.wait_for_selector(f".doc-listener[data-agent={AGENT_ID}]", timeout=WAIT_MS)
    clock.advance(SILENT_FOR_SECONDS)
    page.wait_for_selector(HEADER_SILENT_CHIP, timeout=WAIT_MS)
    page.click(f"#language-switcher button[data-language='{OTHER[language]}']")
    assert texts(page, HEADER_SILENT_CHIP) == [SILENT[OTHER[language]]]
    assert texts(page, TOC_SILENT_CHIP) == [SILENT[OTHER[language]]]


@pytest.mark.parametrize("language", ["en", "pl"])
@pytest.mark.parametrize("viewport", [DESKTOP, PHONE], ids=["1440", "375"])
def test_chip_screenshots_adr_0054(hub, page, slug, clock, language, viewport):
    page.set_viewport_size(viewport)
    set_status(hub, page, slug, "in_progress")
    open_doc(hub, page, slug, language)
    page.wait_for_selector(f".doc-listener[data-agent={AGENT_ID}]", timeout=WAIT_MS)
    clock.advance(SILENT_FOR_SECONDS)
    page.wait_for_selector(HEADER_SILENT_CHIP, timeout=WAIT_MS)
    assert page.locator(HEADER_SILENT_CHIP).is_visible()
    screenshot(page, language, viewport["width"])
