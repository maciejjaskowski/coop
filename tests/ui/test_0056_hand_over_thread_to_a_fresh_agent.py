"""ADR 0056: start a fresh agent and hand a thread over to it, in a real browser."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

SHOTS_DIR = os.environ.get("HAND_OVER_SHOTS_DIR")
AGENT_ID = "agent-old"
PROPOSED_NOTE = "Fresh note written by the old agent."
POLL_TIMEOUT_MS = 8000
NOTE_SAVE = '[data-section-id="notatka-wspolna"] button:has-text("Save")'
START_BUTTON = "#start-fresh-agent"
ONBOARDING_COMMAND = "#onboarding-command"
COPY_BUTTON = "#copy-onboarding"
COPY_STATUS = "#copy-status"
HAND_OVER_BUTTON = "[data-hand-over-start]"
HAND_OVER_STATUS = "#hand-over-status"
REVIEW_BUTTON = "[data-hand-over-review]"
STOP_BUTTON = "[data-hand-over-stop]"
LISTENER = ".doc-listener"
POLISH = "pl"
LANGUAGE_KEY = "interactive-doc-lang"
VIEWPORTS = {"375": {"width": 375, "height": 800}, "768": {"width": 768, "height": 900}, "1440": {"width": 1440, "height": 900}}
PHONE_TOUCH_TARGET_PX = 44


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name))


@pytest.fixture
def doc_page(page, hub):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=hub.url)
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Hand-over demo"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": AGENT_ID})
    page.request.put(f"{hub.url}/api/shared-note", data={"doc": slug, "text": "Old note."})
    page.slug = slug
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(HAND_OVER_BUTTON, timeout=POLL_TIMEOUT_MS)
    return page


def fake_agent_answers(page, hub):
    state = page.request.get(f"{hub.url}/api/state?doc={page.slug}").json()
    page.request.post(f"{hub.url}/api/shared-note/propose", data={"doc": page.slug, "text": PROPOSED_NOTE})
    page.request.post(
        f"{hub.url}/api/hand-over/answer",
        data={"doc": page.slug, "hand_over_id": state["hand_over"]["id"], "agent_id": AGENT_ID},
    )


def test_adr_0056_start_fresh_agent_shows_a_copyable_onboarding_command(doc_page):
    doc_page.click(START_BUTTON)
    doc_page.wait_for_function(f"document.querySelector('{ONBOARDING_COMMAND}').value !== ''")
    command = doc_page.locator(ONBOARDING_COMMAND).input_value()
    assert doc_page.slug in command and "/api/agents.md" in command
    doc_page.click(COPY_BUTTON)
    assert doc_page.evaluate("navigator.clipboard.readText()") == command


def test_adr_0056_hand_over_accepts_the_proposed_note_then_removes_the_old_listener(doc_page, hub):
    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)
    assert doc_page.locator(STOP_BUTTON).count() == 1
    fake_agent_answers(doc_page, hub)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=done]", timeout=POLL_TIMEOUT_MS)
    doc_page.click(REVIEW_BUTTON)
    doc_page.click(NOTE_SAVE)
    doc_page.wait_for_selector(f"{STOP_BUTTON}:not([disabled])", timeout=POLL_TIMEOUT_MS)
    assert doc_page.locator(LISTENER).count() == 1
    doc_page.click(STOP_BUTTON)
    doc_page.wait_for_selector(LISTENER, state="hidden", timeout=POLL_TIMEOUT_MS)
    note = doc_page.request.get(f"{hub.url}/api/state?doc={doc_page.slug}").json()["shared_note"]["text"]
    assert note == PROPOSED_NOTE


def test_adr_0056_hand_over_can_be_skipped_before_the_agent_answers(doc_page):
    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(STOP_BUTTON, timeout=POLL_TIMEOUT_MS)
    doc_page.click(STOP_BUTTON)
    doc_page.click(STOP_BUTTON)
    doc_page.wait_for_selector(LISTENER, state="hidden", timeout=POLL_TIMEOUT_MS)


def test_adr_0056_stopping_while_pending_needs_a_second_click(doc_page):
    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(STOP_BUTTON, timeout=POLL_TIMEOUT_MS)
    doc_page.click(STOP_BUTTON)
    assert "click again" in doc_page.locator(STOP_BUTTON).inner_text().lower()
    assert doc_page.locator(LISTENER).count() == 1
    doc_page.click(STOP_BUTTON)
    doc_page.wait_for_selector(LISTENER, state="hidden", timeout=POLL_TIMEOUT_MS)


def test_adr_0056_copy_is_announced_in_a_live_region_and_the_command_is_fully_visible(doc_page):
    doc_page.click(START_BUTTON)
    doc_page.wait_for_function(f"document.querySelector('{ONBOARDING_COMMAND}').value !== ''")
    field = doc_page.locator(ONBOARDING_COMMAND)
    assert field.evaluate("el => el.scrollHeight <= el.clientHeight + 1")
    doc_page.click(COPY_BUTTON)
    assert doc_page.locator(COPY_STATUS).get_attribute("role") == "status"
    doc_page.wait_for_function(f"document.querySelector('{COPY_STATUS}').textContent === 'Copied'")
    assert doc_page.locator(COPY_BUTTON).inner_text() == "Copy command"
    assert field.evaluate("el => el.selectionStart === el.selectionEnd") and doc_page.evaluate("window.getSelection().toString() === ''")


def test_adr_0056_help_line_explains_hand_over_and_start_fresh_agent(doc_page):
    help_text = doc_page.locator("#hand-over-help").inner_text()
    assert "Hand over" in help_text and "Start fresh agent" in help_text


def test_adr_0056_timed_out_offers_to_hand_over_again_and_stop_without_a_note(doc_page, hub, monkeypatch):
    from datetime import timedelta

    from interactive_docs import storage

    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)
    later = storage.utc_now() + timedelta(seconds=storage.HAND_OVER_TIMEOUT_SECONDS + 1)
    monkeypatch.setattr(storage, "utc_now", lambda: later)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=timed_out]", timeout=POLL_TIMEOUT_MS)
    assert "note" not in doc_page.locator(STOP_BUTTON).inner_text().lower()
    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)


def test_adr_0056_states_differ_by_icon_and_border_not_only_by_colour(doc_page, hub):
    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)
    pending_icon = doc_page.locator(f"{HAND_OVER_STATUS} span").inner_text()
    fake_agent_answers(doc_page, hub)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=done]", timeout=POLL_TIMEOUT_MS)
    done_icon = doc_page.locator(f"{HAND_OVER_STATUS} span").inner_text()
    assert pending_icon and done_icon and pending_icon != done_icon
    assert doc_page.locator(HAND_OVER_STATUS).evaluate("el => getComputedStyle(el).borderLeftWidth") == "4px"


def test_adr_0056_other_listeners_keep_their_controls_during_a_hand_over(doc_page, hub):
    other = "agent-other"
    doc_page.request.post(f"{hub.url}/api/listen", data={"doc": doc_page.slug, "agent_id": other})
    doc_page.wait_for_selector(f"[data-hand-over-start][data-agent={other}]", timeout=POLL_TIMEOUT_MS)
    doc_page.click(f"[data-hand-over-start][data-agent={AGENT_ID}]")
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)
    doc_page.click(f"[data-hand-over-stop][data-agent={other}]")
    doc_page.wait_for_function("document.querySelectorAll('.doc-listener').length === 1", timeout=POLL_TIMEOUT_MS)
    assert doc_page.locator(f"[data-hand-over-stop][data-agent={AGENT_ID}]").count() == 1


def test_adr_0056_proposal_banner_is_translated_in_polish(doc_page, hub):
    doc_page.request.post(f"{hub.url}/api/shared-note/propose", data={"doc": doc_page.slug, "text": PROPOSED_NOTE})
    doc_page.evaluate(f"localStorage.setItem('{LANGUAGE_KEY}', '{POLISH}')")
    doc_page.reload()
    doc_page.wait_for_selector("[data-pinned-note-proposal]", timeout=POLL_TIMEOUT_MS)
    doc_page.click("[data-pinned-note-proposal]")
    doc_page.wait_for_selector(".shared-note-diff-box", timeout=POLL_TIMEOUT_MS)
    banner = doc_page.locator('.shared-note-section').inner_text()
    assert "zaproponował" in banner and "Claude proposed" not in banner


def test_adr_0056_hand_over_shows_timed_out(doc_page, hub, monkeypatch):
    from datetime import timedelta

    from interactive_docs import storage

    doc_page.click(HAND_OVER_BUTTON)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=pending]", timeout=POLL_TIMEOUT_MS)
    later = storage.utc_now() + timedelta(seconds=storage.HAND_OVER_TIMEOUT_SECONDS + 1)
    monkeypatch.setattr(storage, "utc_now", lambda: later)
    doc_page.wait_for_selector(f"{HAND_OVER_STATUS}[data-hand-over-state=timed_out]", timeout=POLL_TIMEOUT_MS)


@pytest.mark.parametrize("width", sorted(VIEWPORTS))
@pytest.mark.parametrize("language", ["en", POLISH])
def test_adr_0056_hand_over_controls_fit_and_have_touch_targets(browser, hub, width, language):
    page = browser.new_page(viewport=VIEWPORTS[width])
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Hand-over layout"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": AGENT_ID})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(HAND_OVER_BUTTON, timeout=POLL_TIMEOUT_MS)
    page.click(START_BUTTON)
    page.click(HAND_OVER_BUTTON)
    page.wait_for_selector(STOP_BUTTON, timeout=POLL_TIMEOUT_MS)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    if int(width) <= 768:
        for selector in (START_BUTTON, COPY_BUTTON, STOP_BUTTON):
            assert page.locator(selector).bounding_box()["height"] >= PHONE_TOUCH_TARGET_PX
    shot(page, f"hand-over-{language}-{width}.png")
