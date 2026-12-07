"""ADR 0052: drafts survive reload, stay apart from the Outbox, in a real browser."""

import json

import pytest

from draft_timing import CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS
from interactive_docs import storage
from seeding import VISIBLE_COMMENT_BOX

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

SEND_BUTTON = "form button:has-text('Send')"
SENT = "[data-send-status=sent]"
FAILED = "[data-send-status=failed]"
MORE_TEXT = " and more"
FIRST_SECTION = "Alpha"
SECOND_SECTION = "Beta"
FIRST_DRAFT = "first draft text"
SECOND_DRAFT = "second draft text\nwith two lines"
WAIT_MS = 15000
HOLD_POLL_MS = 20
CLOCK_START_MS = 1_000_000_000_000
DEBOUNCE_MARGIN_MS = 200
DEBOUNCE_ELAPSED_WAIT_MS = storage.DRAFTS.save_debounce_ms + DEBOUNCE_MARGIN_MS
CLOCK_PAUSE_MS = CLOCK_START_MS + CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS


def create_doc(hub, page, title, section_titles):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": title}).json()["slug"]
    section_ids = [
        page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": section_title}).json()["id"]
        for section_title in section_titles
    ]
    return slug, section_ids


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()


def box_for(page, section_id):
    return page.locator(f"textarea[data-compose-for='{section_id}']")


def stored_drafts(page, slug):
    raw = page.evaluate(f"localStorage.getItem('{storage.DRAFTS.storage_key_prefix}:{slug}')")
    return json.loads(raw) if raw else {}


def wait_for_stored_draft(page, slug, section_id, text):
    key = f"{storage.DRAFTS.storage_key_prefix}:{slug}"
    page.wait_for_function(
        "([key, sectionId, text]) => {"
        " const raw = localStorage.getItem(key);"
        " return raw !== null && JSON.parse(raw)[sectionId] === text; }",
        arg=[key, section_id, text],
        timeout=WAIT_MS,
    )


def wait_for_held_request(page, held):
    waited_ms = 0
    while not held:
        assert waited_ms < WAIT_MS, "the comment request never reached the route handler"
        page.wait_for_timeout(HOLD_POLL_MS)
        waited_ms += HOLD_POLL_MS


@pytest.fixture
def two_sections(hub, page):
    slug, section_ids = create_doc(hub, page, "Drafts", [FIRST_SECTION, SECOND_SECTION])
    open_doc(hub, page, slug)
    return slug, section_ids


def test_drafts_in_two_sections_return_after_reload(hub, page, two_sections):
    slug, (first_id, second_id) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    box_for(page, second_id).fill(SECOND_DRAFT)
    wait_for_stored_draft(page, slug, first_id, FIRST_DRAFT)
    wait_for_stored_draft(page, slug, second_id, SECOND_DRAFT)

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert box_for(page, first_id).input_value() == FIRST_DRAFT
    assert box_for(page, second_id).input_value() == SECOND_DRAFT


def test_draft_typed_just_before_reload_is_not_lost(hub, page, two_sections):
    _, (first_id, _) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert box_for(page, first_id).input_value() == FIRST_DRAFT


def test_sent_comment_draft_is_deleted_and_other_draft_remains(hub, page, two_sections):
    slug, (first_id, second_id) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    box_for(page, second_id).fill(SECOND_DRAFT)
    wait_for_stored_draft(page, slug, first_id, FIRST_DRAFT)
    wait_for_stored_draft(page, slug, second_id, SECOND_DRAFT)
    page.locator("form", has=box_for(page, first_id)).locator("button:has-text('Send')").click()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert stored_drafts(page, slug) == {second_id: SECOND_DRAFT}
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert box_for(page, first_id).input_value() == ""
    assert box_for(page, second_id).input_value() == SECOND_DRAFT


def test_clearing_the_box_deletes_the_draft(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    wait_for_stored_draft(page, slug, first_id, FIRST_DRAFT)
    box_for(page, first_id).fill("")

    assert stored_drafts(page, slug) == {}
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()
    assert box_for(page, first_id).input_value() == ""


def test_draft_is_not_shown_as_sent_comment_or_in_outbox(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    wait_for_stored_draft(page, slug, first_id, FIRST_DRAFT)
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert page.locator("[data-send-status]").count() == 0
    outbox = page.evaluate(f"localStorage.getItem('{storage.OUTBOX.storage_key_prefix}:{slug}')")
    assert json.loads(outbox or "[]") == []
    assert not (storage.DATA_DIR / slug / "comments.jsonl").exists()


def test_text_typed_while_send_is_in_flight_survives_reload(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    held = []
    page.clock.install(time=CLOCK_START_MS)
    page.clock.pause_at(CLOCK_PAUSE_MS)
    page.route("**/api/comment", lambda route: held.append(route))
    box_for(page, first_id).fill(FIRST_DRAFT)
    page.locator("form", has=box_for(page, first_id)).locator("button:has-text('Send')").click()
    wait_for_held_request(page, held)
    box_for(page, first_id).fill(FIRST_DRAFT + MORE_TEXT)
    page.wait_for_timeout(DEBOUNCE_ELAPSED_WAIT_MS)
    assert stored_drafts(page, slug).get(first_id) != FIRST_DRAFT + MORE_TEXT
    held[0].continue_()
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()

    assert box_for(page, first_id).input_value() == FIRST_DRAFT + MORE_TEXT


def test_failed_send_then_reload_shows_text_once_in_bubble_then_clears_both(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    page.route("**/api/comment", lambda route: route.abort())
    box_for(page, first_id).fill(FIRST_DRAFT)
    page.locator("form", has=box_for(page, first_id)).locator("button:has-text('Send')").click()
    page.wait_for_selector(FAILED)

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()
    page.wait_for_selector(FAILED)

    assert box_for(page, first_id).input_value() == ""
    assert page.locator(FAILED).count() == 1

    page.unroute("**/api/comment")
    page.wait_for_selector(SENT, timeout=WAIT_MS)

    assert box_for(page, first_id).input_value() == ""
    assert stored_drafts(page, slug) == {}
    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()
    assert box_for(page, first_id).input_value() == ""


@pytest.mark.parametrize("corrupted", ["null", "[1, 2]", '"text"', "7", "{not json"])
def test_corrupted_stored_drafts_do_not_break_the_page(hub, page, corrupted):
    slug, section_ids = create_doc(hub, page, "Corrupt", [FIRST_SECTION, SECOND_SECTION])
    key = f"{storage.DRAFTS.storage_key_prefix}:{slug}"
    page.add_init_script(f"localStorage.setItem({json.dumps(key)}, {json.dumps(corrupted)})")

    open_doc(hub, page, slug)
    box_for(page, section_ids[0]).fill(FIRST_DRAFT)

    assert box_for(page, section_ids[0]).input_value() == FIRST_DRAFT


def test_unavailable_local_storage_does_not_break_the_page(hub, page):
    slug, section_ids = create_doc(hub, page, "NoStorage", [FIRST_SECTION, SECOND_SECTION])
    page.add_init_script("Object.defineProperty(window, 'localStorage', { get() { throw new Error('denied'); } })")

    open_doc(hub, page, slug)
    box_for(page, section_ids[0]).fill(FIRST_DRAFT)

    assert box_for(page, section_ids[0]).input_value() == FIRST_DRAFT


def test_draft_survives_poll_rerender_when_agent_reply_arrives(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    page.request.post(f"{hub.url}/api/reply", data={"doc": slug, "section_id": first_id, "text": "agent says hi"})
    page.wait_for_selector("text=agent says hi", timeout=WAIT_MS)

    assert box_for(page, first_id).input_value() == FIRST_DRAFT


def test_drafts_of_one_doc_never_appear_in_another(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    box_for(page, first_id).fill(FIRST_DRAFT)
    wait_for_stored_draft(page, slug, first_id, FIRST_DRAFT)
    other_slug, other_ids = create_doc(hub, page, "Other", [FIRST_SECTION, SECOND_SECTION])

    open_doc(hub, page, other_slug)

    assert box_for(page, other_ids[0]).input_value() == ""
    assert stored_drafts(page, other_slug) == {}


def test_draft_typed_after_failed_send_is_restored_beside_the_bubble(hub, page, two_sections):
    slug, (first_id, _) = two_sections
    page.route("**/api/comment", lambda route: route.abort())
    box_for(page, first_id).fill(FIRST_DRAFT)
    page.locator("form", has=box_for(page, first_id)).locator("button:has-text('Send')").click()
    page.wait_for_selector(FAILED)
    box_for(page, first_id).fill(SECOND_DRAFT)
    wait_for_stored_draft(page, slug, first_id, SECOND_DRAFT)

    page.reload()
    page.locator(VISIBLE_COMMENT_BOX).nth(1).wait_for()
    page.wait_for_selector(FAILED)

    assert box_for(page, first_id).input_value() == SECOND_DRAFT
    assert page.locator(FAILED).count() == 1
