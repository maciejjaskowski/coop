"""ADR 0051: entry, note, task and pending-comment ids are inert data in inline handlers, in a real browser."""

import json
from http import HTTPStatus

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 500
NOTE_FLAG = "__pwn_note_id"
TASK_FLAG = "__pwn_task_id"
PENDING_FLAG = "__pwn_pending_id"
FLAGS = [NOTE_FLAG, TASK_FLAG, PENDING_FLAG]
BROKEN_IMAGE = "broken-image-source"
HOSTILE_NOTE_ID = f"n');window.{NOTE_FLAG}=1;('\"><img src={BROKEN_IMAGE} onerror=\"window.{NOTE_FLAG}=2"
HOSTILE_TASK_ID = f"t');window.{TASK_FLAG}=1;('\"><img src={BROKEN_IMAGE} onerror=\"window.{TASK_FLAG}=2"
HOSTILE_PENDING_ID = f"p');window.{PENDING_FLAG}=1;('\"><img src={BROKEN_IMAGE} onerror=\"window.{PENDING_FLAG}=2"
TIMESTAMP = "2026-12-01T09:00:00+00:00"
NOTE_TITLE = "Hostile note"
EDITED_NOTE_TITLE = "Edited hostile note"
TASK_NAME = "Hostile task"
PENDING_TEXT = "pending hostile text"
NOTE_CARD = "article:has-text('Hostile note')"
NOTE_EDIT_BUTTON = "button:has-text('Edit')"
NOTE_DELETE_BUTTON = "button:has-text('Delete')"
NOTE_SAVE_BUTTON = "form[data-note-id] button:has-text('Save')"
NOTE_TITLE_FIELD = "form[data-note-id] input[name=title]"
TASK_ROW = "#toc-tasks li"
TASK_DONE_BUTTON = "#toc-tasks button:has-text('done')"
RETRY_BUTTON = "button:has-text('retry now')"
COPY_BUTTON = "button:has-text('copy text')"
SENT = "[data-send-status=sent]"
FAILED = "[data-send-status=failed]"
COMMENT_PATH = "/api/comment"
COMMENT_ROUTE = f"**{COMMENT_PATH}"
BAD_COMMENT_ID_ERROR = "bad comment id"
CLIPBOARD_LOG = "__clipboard_log"
CLIPBOARD_STUB = f"window.{CLIPBOARD_LOG} = []; Object.defineProperty(navigator, 'clipboard', {{value: {{writeText: t => window.{CLIPBOARD_LOG}.push(t)}}}});"
INJECTED_ELEMENTS = "img[onerror]"
WAIT_MS = 15000


@pytest.fixture
def viewport():
    return {"width": 1440, "height": 900}


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Handlers"}).json()["slug"]


def doc_file(slug, name):
    return storage.DATA_DIR / slug / name


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("textarea[data-compose-for]", timeout=RENDER_TIMEOUT_MS)


def comment_lines(slug):
    path = doc_file(slug, "comments.jsonl")
    return path.read_text().splitlines() if path.exists() else []


def assert_nothing_executed(page):
    page.wait_for_timeout(SETTLE_MS)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag
    assert page.locator(INJECTED_ELEMENTS).count() == 0


def seed_note(slug):
    note = {"id": HOSTILE_NOTE_ID, "title": NOTE_TITLE, "body": "body", "created_ts": TIMESTAMP, "updated_ts": TIMESTAMP}
    doc_file(slug, "notes.json").write_text(json.dumps([note]))


def seed_task(slug):
    task = {"id": HOSTILE_TASK_ID, "name": TASK_NAME, "status": "review", "source_doc": slug, "created_ts": TIMESTAMP, "updated_ts": TIMESTAMP}
    doc_file(slug, "tasks.json").write_text(json.dumps([task]))


def seed_pending_outbox(page, slug):
    state = json.loads(doc_file(slug, "state.json").read_text())
    entry = {"id": HOSTILE_PENDING_ID, "sectionId": state["sections"][0]["id"], "text": PENDING_TEXT, "ts": TIMESTAMP}
    key = f"{storage.OUTBOX.storage_key_prefix}:{slug}"
    page.add_init_script(f"if (!localStorage.getItem({json.dumps(key)})) localStorage.setItem({json.dumps(key)}, {json.dumps(json.dumps([entry]))});")


def test_hostile_note_id_edits_saves_and_deletes_without_running_script(hub, page, slug):
    seed_note(slug)
    open_doc(hub, page, slug)
    page.wait_for_selector(NOTE_CARD, timeout=RENDER_TIMEOUT_MS)
    assert_nothing_executed(page)

    page.locator(NOTE_CARD).locator(NOTE_EDIT_BUTTON).click()
    page.locator(NOTE_TITLE_FIELD).fill(EDITED_NOTE_TITLE)
    page.locator(NOTE_SAVE_BUTTON).click()
    page.wait_for_selector(f"article:has-text('{EDITED_NOTE_TITLE}')", timeout=RENDER_TIMEOUT_MS)
    assert json.loads(doc_file(slug, "notes.json").read_text())[0]["title"] == EDITED_NOTE_TITLE

    page.once("dialog", lambda dialog: dialog.accept())
    page.locator(f"article:has-text('{EDITED_NOTE_TITLE}')").locator(NOTE_DELETE_BUTTON).click()
    page.wait_for_selector(f"article:has-text('{EDITED_NOTE_TITLE}')", state="detached", timeout=RENDER_TIMEOUT_MS)
    assert json.loads(doc_file(slug, "notes.json").read_text()) == []
    assert_nothing_executed(page)


def test_hostile_task_id_completes_without_running_script(hub, page, slug):
    seed_task(slug)
    open_doc(hub, page, slug)
    page.wait_for_selector(TASK_DONE_BUTTON, timeout=RENDER_TIMEOUT_MS)
    assert_nothing_executed(page)

    with page.expect_response(lambda response: response.url.endswith("/complete")):
        page.locator(TASK_DONE_BUTTON).click()
    page.wait_for_selector(TASK_ROW, state="detached", timeout=RENDER_TIMEOUT_MS)
    assert json.loads(doc_file(slug, "tasks.json").read_text())[0]["status"] == "done"
    assert_nothing_executed(page)


def test_hostile_pending_id_is_rejected_by_hub_and_never_runs_script(hub, page, slug, sensitive_mode_off):
    seed_pending_outbox(page, slug)
    page.add_init_script(CLIPBOARD_STUB)
    page.route(COMMENT_ROUTE, lambda route: route.abort())
    open_doc(hub, page, slug)
    page.wait_for_selector(COPY_BUTTON, timeout=WAIT_MS)
    assert_nothing_executed(page)

    page.locator(COPY_BUTTON).click()
    assert page.evaluate(f"window.{CLIPBOARD_LOG}") == [PENDING_TEXT]

    page.unroute(COMMENT_ROUTE)
    with page.expect_response(lambda response: response.request.method == "POST" and response.url.endswith(COMMENT_PATH), timeout=WAIT_MS) as retry:
        page.locator(RETRY_BUTTON).click()
    assert retry.value.request.post_data_json["id"] == HOSTILE_PENDING_ID
    assert retry.value.status == HTTPStatus.BAD_REQUEST
    assert retry.value.json()["error"] == BAD_COMMENT_ID_ERROR
    page.wait_for_selector(FAILED, timeout=WAIT_MS)
    assert comment_lines(slug) == []
    assert_nothing_executed(page)
