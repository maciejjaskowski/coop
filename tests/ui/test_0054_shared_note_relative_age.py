"""ADR 0054: the saved label and the proposal banners of the shared note show a relative age, never 0h00."""

from datetime import datetime, timedelta, timezone

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
WAIT_MS = 15000
COMMENT_BOX = "textarea[data-compose-for]"
EDIT_BUTTON = ".shared-note-section button[onclick='editSharedNote()']"
SAVED_LABEL = ".shared-note-section span.text-indigo-400"
PROPOSAL_BANNER = ".shared-note-section span.text-amber-800"
NEWER_BANNER = ".shared-note-section span.text-sky-800"
NOTE_TEXT = "Stay terse."
FIRST_PROPOSAL = "Stay concise."
SECOND_PROPOSAL = "Stay very concise."
MINUTES_LATER = 7
NEWER_PROPOSAL_MINUTES = MINUTES_LATER - 1
MS_PER_SECOND = 1000
ZERO_HOURS_FORMAT = "0h00"
SAVED_TS_PATH = ["shared_note", "updated_ts"]
PROPOSED_TS_PATH = ["pending_shared_note_proposal", "proposed_ts"]
SAVED_LABELS = {"en": f"Last saved {MINUTES_LATER}m ago", "pl": f"Ostatnio zapisano {MINUTES_LATER} min temu"}
UPDATE_BANNERS = {"en": f"Claude proposed an update to this note {MINUTES_LATER}m ago", "pl": f"Claude zaproponował zmianę tej notatki {MINUTES_LATER} min temu"}
NEWER_BANNERS = {"en": f"Claude proposed a newer update to this note {NEWER_PROPOSAL_MINUTES}m ago", "pl": f"Claude zaproponował nowszą zmianę tej notatki {NEWER_PROPOSAL_MINUTES} min temu"}
JUST_NOW = {"en": "Last saved just now", "pl": "Ostatnio zapisano przed chwilą"}


@pytest.fixture
def slug(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Relative age"}).json()["slug"]
    page.request.put(f"{hub.url}/api/shared-note", data={"doc": slug, "text": NOTE_TEXT})
    return slug


def propose(hub, page, slug, text):
    page.request.post(f"{hub.url}/api/shared-note/propose", data={"doc": slug, "text": text})


def timestamp_of(hub, page, slug, field_path):
    value = page.request.get(f"{hub.url}/api/state?doc={slug}").json()
    for key in field_path:
        value = value[key]
    return value


def open_doc(hub, page, slug, language, anchor_path, minutes_after_anchor, ready_selector=EDIT_BUTTON):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    anchor_ts = timestamp_of(hub, page, slug, anchor_path)
    anchor_ms = page.evaluate(f"new Date('{anchor_ts}').getTime()")
    anchor = datetime.fromtimestamp(anchor_ms / MS_PER_SECOND, tz=timezone.utc)
    page.clock.set_fixed_time(anchor + timedelta(minutes=minutes_after_anchor))
    page.reload()
    page.wait_for_selector(COMMENT_BOX, state="attached", timeout=WAIT_MS)
    page.wait_for_selector(ready_selector, timeout=WAIT_MS)


@pytest.mark.parametrize("language", ["en", "pl"])
def test_saved_label_shows_a_relative_age_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language, SAVED_TS_PATH, MINUTES_LATER)
    page.click(EDIT_BUTTON)
    assert page.locator(SAVED_LABEL).first.inner_text() == SAVED_LABELS[language]


@pytest.mark.parametrize("language", ["en", "pl"])
def test_fresh_save_reads_just_now_not_zero_hours_adr_0054(hub, page, slug, language):
    open_doc(hub, page, slug, language, SAVED_TS_PATH, 0)
    page.click(EDIT_BUTTON)
    label = page.locator(SAVED_LABEL).first.inner_text()
    assert label == JUST_NOW[language]
    assert ZERO_HOURS_FORMAT not in label


@pytest.mark.parametrize("language", ["en", "pl"])
def test_proposal_banner_shows_a_relative_age_adr_0054(hub, page, slug, language):
    propose(hub, page, slug, FIRST_PROPOSAL)
    open_doc(hub, page, slug, language, PROPOSED_TS_PATH, MINUTES_LATER, PROPOSAL_BANNER)
    assert page.locator(PROPOSAL_BANNER).first.inner_text().startswith(UPDATE_BANNERS[language])


@pytest.mark.parametrize("language", ["en", "pl"])
def test_newer_proposal_banner_shows_a_relative_age_adr_0054(hub, page, slug, language):
    propose(hub, page, slug, FIRST_PROPOSAL)
    open_doc(hub, page, slug, language, PROPOSED_TS_PATH, MINUTES_LATER, PROPOSAL_BANNER)
    propose(hub, page, slug, SECOND_PROPOSAL)
    page.wait_for_selector(NEWER_BANNER, timeout=WAIT_MS)
    banner = page.locator(NEWER_BANNER).first.inner_text()
    assert ZERO_HOURS_FORMAT not in banner
    assert banner.startswith(NEWER_BANNERS[language])
