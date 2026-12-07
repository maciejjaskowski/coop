"""The scroll save and restore delays of the thread list page come from ui.scroll_save_delay_ms and ui.scroll_restore_delay_ms."""

import pytest

from interactive_docs import storage
from seeding import seed_doc

pytestmark = pytest.mark.ui

FRAME = "#doc-frame"
THREAD_LINK = ".thread-link"
RENDER_TIMEOUT_MS = 5000
CONFIGURED_SAVE_DELAY_MS = 1234
CONFIGURED_RESTORE_DELAY_MS = 2345
TALL_SECTION_PARAGRAPHS = 80
SCROLL_TARGET_PX = 300
RECORD_TIMER_DELAYS_SCRIPT = """
window.recordedTimerDelays = [];
const originalSetTimeout = window.setTimeout;
window.setTimeout = (callback, delay, ...rest) => {
  window.recordedTimerDelays.push(delay);
  return originalSetTimeout(callback, delay, ...rest);
};
"""
RECORDED_DELAYS_SCRIPT = "window.recordedTimerDelays"
SCROLL_FRAME_SCRIPT = f"window.scrollTo(0, {SCROLL_TARGET_PX})"


def tall_section(_title):
    return "<p>filler</p>" * TALL_SECTION_PARAGRAPHS


@pytest.fixture
def configured_delays(monkeypatch):
    monkeypatch.setattr(
        storage,
        "UI",
        storage.UI.model_copy(
            update={
                "scroll_save_delay_ms": CONFIGURED_SAVE_DELAY_MS,
                "scroll_restore_delay_ms": CONFIGURED_RESTORE_DELAY_MS,
            }
        ),
    )


def open_thread_in_split_pane(hub, page):
    slug = seed_doc("Scroll Delays", ["Tall"], tall_section)
    page.add_init_script(RECORD_TIMER_DELAYS_SCRIPT)
    page.goto(f"{hub.url}/?doc={slug}")
    page.wait_for_selector(THREAD_LINK, timeout=RENDER_TIMEOUT_MS)
    page.wait_for_function(
        "document.querySelector('#doc-frame').contentDocument?.readyState === 'complete'",
        timeout=RENDER_TIMEOUT_MS,
    )
    return page.frame_locator(FRAME).locator("body")


def test_scroll_restore_timer_uses_the_configured_delay(hub, page, configured_delays):
    open_thread_in_split_pane(hub, page)

    assert CONFIGURED_RESTORE_DELAY_MS in page.evaluate(RECORDED_DELAYS_SCRIPT)


def test_scroll_save_timer_uses_the_configured_delay(hub, page, configured_delays):
    body = open_thread_in_split_pane(hub, page)
    body.evaluate(SCROLL_FRAME_SCRIPT)

    page.wait_for_function(
        f"window.recordedTimerDelays.includes({CONFIGURED_SAVE_DELAY_MS})",
        timeout=RENDER_TIMEOUT_MS,
    )
