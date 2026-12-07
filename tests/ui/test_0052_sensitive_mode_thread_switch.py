"""ADR 0052 (sensitive-mode amendment): Drafts and the Outbox survive a thread switch in the split pane and are lost on a page reload."""

import pytest

from interactive_docs import storage
from seeding import VISIBLE_COMMENT_BOX, seed_doc

pytestmark = pytest.mark.ui

FRAME = "#doc-frame"
THREAD_LINK = ".thread-link"
FAILED = "[data-send-status=failed]"
DRAFT_TEXT = "private draft text"
OUTBOX_TEXT = "private queued text"
RENDER_TIMEOUT_MS = 5000
DEBOUNCE_MARGIN_MS = 200
DRAFT_SAVED_WAIT_MS = storage.DRAFTS.save_debounce_ms + DEBOUNCE_MARGIN_MS
BADGE = "#sensitive-badge"
SWITCH_PHRASE = "switch to another thread"
RELOAD_PHRASE = "lost if you reload"
MEMORY_STORE_KEYS_JS = "Array.from(memoryStore.keys())"
READ_ONLY_PARENT_STORE_JS = "window[SENSITIVE_MEMORY_STORE_NAME] = { get: () => undefined }"
RELOAD_FRAME_JS = "location.reload()"
STORAGE_KEYS_JS = "Object.keys(localStorage)"
CONTENT_KEY_PREFIXES = (storage.DRAFTS.storage_key_prefix, storage.OUTBOX.storage_key_prefix)


def open_split_pane(hub, page, first_slug):
    page.goto(f"{hub.url}/?doc={first_slug}")
    page.wait_for_selector(THREAD_LINK, timeout=RENDER_TIMEOUT_MS)
    frame = page.frame_locator(FRAME)
    frame.locator(VISIBLE_COMMENT_BOX).first.wait_for()
    return frame


def switch_to(page, slug):
    page.locator(f"{THREAD_LINK}[href*='{slug}'], {THREAD_LINK}[data-slug='{slug}']").first.click()
    page.frame_locator(FRAME).locator(VISIBLE_COMMENT_BOX).first.wait_for()


def content_keys(page):
    return [key for key in page.evaluate(STORAGE_KEYS_JS) if key.startswith(CONTENT_KEY_PREFIXES)]


@pytest.fixture
def two_docs(hub, monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", True)
    return seed_doc("First", ["Alpha"]), seed_doc("Second", ["Alpha"])


def test_draft_survives_a_thread_switch_and_nothing_reaches_local_storage_adr_0052(hub, page, two_docs):
    first, second = two_docs
    frame = open_split_pane(hub, page, first)
    frame.locator(VISIBLE_COMMENT_BOX).first.fill(DRAFT_TEXT)
    page.wait_for_timeout(DRAFT_SAVED_WAIT_MS)

    switch_to(page, second)
    switch_to(page, first)

    assert page.frame_locator(FRAME).locator(VISIBLE_COMMENT_BOX).first.input_value() == DRAFT_TEXT
    assert content_keys(page) == []


def test_draft_of_one_thread_is_absent_in_the_other_thread_and_back_after_switching_back_adr_0052(hub, page, two_docs):
    first, second = two_docs
    frame = open_split_pane(hub, page, first)
    frame.locator(VISIBLE_COMMENT_BOX).first.fill(DRAFT_TEXT)
    page.wait_for_timeout(DRAFT_SAVED_WAIT_MS)

    switch_to(page, second)
    assert page.frame_locator(FRAME).locator(VISIBLE_COMMENT_BOX).first.input_value() == ""

    switch_to(page, first)
    assert page.frame_locator(FRAME).locator(VISIBLE_COMMENT_BOX).first.input_value() == DRAFT_TEXT


def test_outbox_entry_survives_a_thread_switch_adr_0052(hub, page, two_docs):
    first, second = two_docs
    frame = open_split_pane(hub, page, first)
    page.route("**/api/comment", lambda route: route.abort())
    box = frame.locator(VISIBLE_COMMENT_BOX).first
    box.fill(OUTBOX_TEXT)
    frame.locator("form", has=box).locator("button:has-text('Send')").click()
    frame.locator(FAILED).wait_for()

    switch_to(page, second)
    switch_to(page, first)

    page.frame_locator(FRAME).locator(FAILED).wait_for()
    assert content_keys(page) == []


def test_draft_is_lost_on_a_reload_of_the_whole_page_adr_0052(hub, page, two_docs):
    first, second = two_docs
    frame = open_split_pane(hub, page, first)
    frame.locator(VISIBLE_COMMENT_BOX).first.fill(DRAFT_TEXT)
    page.wait_for_timeout(DRAFT_SAVED_WAIT_MS)

    page.reload()
    page.wait_for_selector(THREAD_LINK, timeout=RENDER_TIMEOUT_MS)
    reloaded = page.frame_locator(FRAME)
    reloaded.locator(VISIBLE_COMMENT_BOX).first.wait_for()

    assert reloaded.locator(VISIBLE_COMMENT_BOX).first.input_value() == ""


def test_badge_tooltip_no_longer_says_a_thread_switch_loses_the_text_adr_0052(hub, page, two_docs):
    first, second = two_docs
    open_split_pane(hub, page, first)

    hint = page.frame_locator(FRAME).locator(BADGE).get_attribute("title")

    assert RELOAD_PHRASE in hint
    assert SWITCH_PHRASE not in hint


def test_doc_opened_alone_keeps_its_draft_and_outbox_entry_in_its_own_map_adr_0052(hub, page, two_docs):
    first, _ = two_docs
    page.goto(f"{hub.url}/{first}/doc.html")
    box = page.locator(VISIBLE_COMMENT_BOX).first
    box.wait_for()
    page.route("**/api/comment", lambda route: route.abort())
    box.fill(OUTBOX_TEXT)
    page.wait_for_timeout(DRAFT_SAVED_WAIT_MS)
    keys_after_typing = page.evaluate(MEMORY_STORE_KEYS_JS)
    page.locator("form", has=box).locator("button:has-text('Send')").click()
    page.locator(FAILED).wait_for()
    keys_after_failed_send = page.evaluate(MEMORY_STORE_KEYS_JS)

    assert any(key.startswith(storage.DRAFTS.storage_key_prefix) for key in keys_after_typing)
    assert any(key.startswith(storage.OUTBOX.storage_key_prefix) for key in keys_after_failed_send)
    assert content_keys(page) == []


def test_parent_store_without_a_set_function_is_ignored_and_the_outbox_still_works_adr_0052(hub, page, two_docs):
    first, _ = two_docs
    open_split_pane(hub, page, first)
    page.evaluate(READ_ONLY_PARENT_STORE_JS)
    page.frame_locator(FRAME).locator("body").evaluate(RELOAD_FRAME_JS)
    frame = page.frame_locator(FRAME)
    box = frame.locator(VISIBLE_COMMENT_BOX).first
    box.wait_for()
    page.route("**/api/comment", lambda route: route.abort())
    box.fill(OUTBOX_TEXT)
    frame.locator("form", has=box).locator("button:has-text('Send')").click()

    frame.locator(FAILED).wait_for()
