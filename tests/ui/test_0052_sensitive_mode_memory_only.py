"""ADR 0052 (sensitive-mode amendment): Drafts and the Outbox stay in memory while SENSITIVE_MODE is on."""

import json

import pytest

from interactive_docs import storage
from seeding import VISIBLE_COMMENT_BOX

pytestmark = pytest.mark.ui

FAILED = "[data-send-status=failed]"
DRAFT_TEXT = "private draft text"
OUTBOX_TEXT = "private queued text"
AUTO_OPEN = "#auto-open-on-reply"
MARKER = "[data-change-marker]"
FOLD_TOGGLE = ".reply-fold-toggle"
REPLY_TEXT = "agent reply text"
FIRST_HTML = "<p>alpha beta</p>"
SECOND_HTML = "<p>alpha delta</p>"
WAIT_MS = 15000
BANNER = "#offline-banner"
SAVED_NOTE = "saved in this browser"
MEMORY_ONLY_NOTE = "kept only in this tab and not saved"
BADGE = "#sensitive-badge"
NOTE = "#sensitive-note"
NOTE_TEXT = "Sensitive mode: unsent text is not saved."
NARROW_VIEWPORT = {"width": 375, "height": 800}
BADGE_HINT_PART = "lost if you reload"
DRAFTS_KEY_PREFIX = storage.DRAFTS.storage_key_prefix
OUTBOX_KEY_PREFIX = storage.OUTBOX.storage_key_prefix
STORAGE_ITEM_JS = "key => localStorage.getItem(key)"
SAVE_WAIT_MS = storage.DRAFTS.save_debounce_ms + 200
STORAGE_HAS_KEY_JS = "key => localStorage.getItem(key) !== null"
STORAGE_KEYS_JS = "Object.keys(localStorage)"
SEED_JS = "([key, value]) => localStorage.setItem(key, value)"


def new_doc(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Sensitive"}).json()["slug"]
    section_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": "Alpha"}).json()["id"]
    queued_section_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": "Beta"}).json()["id"]
    return slug, section_id, queued_section_id


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()


def box_for(page, section_id):
    return page.locator(f"textarea[data-compose-for='{section_id}']")


def wait_for_draft_save_window(page, slug):
    if storage.SENSITIVE:
        page.wait_for_timeout(SAVE_WAIT_MS)
    else:
        page.wait_for_function(STORAGE_HAS_KEY_JS, arg=f"{DRAFTS_KEY_PREFIX}:{slug}", timeout=WAIT_MS)


def type_draft_and_queue_outbox_entry(hub, page, slug, section_id, queued_section_id):
    open_doc(hub, page, slug)
    box_for(page, section_id).fill(DRAFT_TEXT)
    wait_for_draft_save_window(page, slug)
    other_box = box_for(page, queued_section_id)
    page.route("**/api/comment", lambda route: route.abort())
    other_box.fill(OUTBOX_TEXT)
    page.locator("form", has=other_box).locator("button:has-text('Send')").click()
    page.wait_for_selector(FAILED)


def stored_keys(page):
    return page.evaluate(STORAGE_KEYS_JS)


@pytest.mark.usefixtures("sensitive_mode_off")
def test_mode_off_writes_draft_and_outbox_to_local_storage_and_restores_after_reload(hub, page):
    slug, section_id, queued_section_id = new_doc(hub, page)
    type_draft_and_queue_outbox_entry(hub, page, slug, section_id, queued_section_id)

    drafts = json.loads(page.evaluate(STORAGE_ITEM_JS, f"{DRAFTS_KEY_PREFIX}:{slug}"))
    outbox = json.loads(page.evaluate(STORAGE_ITEM_JS, f"{OUTBOX_KEY_PREFIX}:{slug}"))
    assert drafts[section_id] == DRAFT_TEXT
    assert [entry["text"] for entry in outbox] == [OUTBOX_TEXT]
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).first.wait_for()
    page.wait_for_selector(FAILED)
    assert box_for(page, section_id).input_value() == DRAFT_TEXT


def test_mode_on_writes_nothing_and_restores_nothing_after_reload(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    slug, section_id, queued_section_id = new_doc(hub, page)
    type_draft_and_queue_outbox_entry(hub, page, slug, section_id, queued_section_id)

    assert box_for(page, section_id).input_value() == DRAFT_TEXT
    assert page.locator(FAILED).count() == 1
    assert [key for key in stored_keys(page) if key.endswith(f":{slug}") and key.startswith((DRAFTS_KEY_PREFIX, OUTBOX_KEY_PREFIX))] == []
    page.unroute("**/api/comment")
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).first.wait_for()

    assert box_for(page, section_id).input_value() == ""
    assert page.locator("[data-send-status]").count() == 0
    assert not (storage.DATA_DIR / slug / "comments.jsonl").exists()


def test_mode_on_deletes_draft_and_outbox_left_by_a_run_with_mode_off(hub, page, monkeypatch):
    slug, section_id, queued_section_id = new_doc(hub, page)
    monkeypatch.setattr(storage, "SENSITIVE", False)
    type_draft_and_queue_outbox_entry(hub, page, slug, section_id, queued_section_id)
    assert f"{DRAFTS_KEY_PREFIX}:{slug}" in stored_keys(page)
    assert f"{OUTBOX_KEY_PREFIX}:{slug}" in stored_keys(page)

    monkeypatch.setattr(storage, "SENSITIVE", True)
    page.unroute("**/api/comment")
    open_doc(hub, page, slug)

    assert f"{DRAFTS_KEY_PREFIX}:{slug}" not in stored_keys(page)
    assert f"{OUTBOX_KEY_PREFIX}:{slug}" not in stored_keys(page)
    assert box_for(page, section_id).input_value() == ""
    assert page.locator("[data-send-status]").count() == 0


def test_mode_on_purge_leaves_other_docs_keys_alone(hub, page):
    slug, _, _ = new_doc(hub, page)
    other_key = f"{DRAFTS_KEY_PREFIX}:other-doc"
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(SEED_JS, [other_key, "{}"])
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).first.wait_for()

    assert other_key in stored_keys(page)


def test_mode_on_keeps_preferences_in_local_storage_while_content_stays_in_memory(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    slug, section_id, queued_section_id = new_doc(hub, page)
    open_doc(hub, page, slug)
    for html in (FIRST_HTML, SECOND_HTML):
        page.request.put(f"{hub.url}/api/section/html", data={"doc": slug, "section_id": section_id, "html": html})
    page.request.post(f"{hub.url}/api/reply", data={"doc": slug, "section_id": section_id, "text": REPLY_TEXT})
    box_for(page, queued_section_id).fill(DRAFT_TEXT)
    page.wait_for_timeout(SAVE_WAIT_MS)
    page.locator(f"[data-entry-id]:has-text('{REPLY_TEXT}') {FOLD_TOGGLE}").click(timeout=WAIT_MS)
    page.locator(AUTO_OPEN).check()

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert page.locator(AUTO_OPEN).is_checked()
    assert not page.get_by_text(REPLY_TEXT).is_visible()
    page.locator(f"[data-change-marker='{section_id}']").wait_for(timeout=WAIT_MS)
    page.locator(f"[data-change-marker='{section_id}']").click()
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()
    assert page.locator(MARKER).count() == 0
    assert box_for(page, queued_section_id).input_value() == ""


@pytest.mark.parametrize(("sensitive", "shown", "hidden"), [(True, MEMORY_ONLY_NOTE, SAVED_NOTE), (False, SAVED_NOTE, MEMORY_ONLY_NOTE)])
def test_failed_send_banner_tells_where_the_message_is_kept(hub, page, monkeypatch, sensitive, shown, hidden):
    monkeypatch.setattr(storage, "SENSITIVE", sensitive)
    slug, section_id, queued_section_id = new_doc(hub, page)
    type_draft_and_queue_outbox_entry(hub, page, slug, section_id, queued_section_id)

    banner_text = page.locator(BANNER).inner_text()

    assert shown in banner_text
    assert hidden not in banner_text
    assert page.locator("button:has-text('retry now')").count() == 1
    assert page.locator("button:has-text('copy text')").count() == 1


def test_sensitive_badge_hint_says_text_is_not_saved_only_in_sensitive_mode(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    slug, _, _ = new_doc(hub, page)
    open_doc(hub, page, slug)

    assert BADGE_HINT_PART in page.locator(BADGE).get_attribute("title")


@pytest.mark.parametrize(("sensitive", "visible"), [(True, True), (False, False)])
def test_visible_note_says_unsent_text_is_not_saved_only_in_sensitive_mode_at_375(hub, page, monkeypatch, sensitive, visible):
    monkeypatch.setattr(storage, "SENSITIVE", sensitive)
    page.set_viewport_size(NARROW_VIEWPORT)
    slug, _, _ = new_doc(hub, page)
    open_doc(hub, page, slug)

    assert page.locator(NOTE).is_visible() is visible
    if visible:
        assert page.locator(NOTE).inner_text() == NOTE_TEXT
        send_box = page.locator("form button:has-text('Send')").first.bounding_box()
        assert send_box["x"] + send_box["width"] <= NARROW_VIEWPORT["width"]


def test_badge_has_no_hint_when_sensitive_mode_is_off(hub, page, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", False)
    slug, _, _ = new_doc(hub, page)
    open_doc(hub, page, slug)

    assert not page.locator(BADGE).get_attribute("title")
