"""ADR 0036 and 0041: pinned shared note and the proposal diff, in a real browser."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

SHOTS_DIR = os.environ.get("PINNED_NOTE_SHOTS_DIR")
FILLER_SECTION_COUNT = 12
FILLER_HTML = "<p>" + "Filler text. " * 80 + "</p>"
LONG_NOTE_LINE_COUNT = 80
PINNED_NOTE_VIEWPORT_SHARE = 0.4
PINNED_NOTE_NARROW_VIEWPORT_SHARE = 0.25
NARROW_VIEWPORT = {"width": 1000, "height": 720}
NOTE_TEXT = "Stay terse and cite sources.\nNever invent numbers.\nAsk before deleting."
PROPOSAL_LINE_COUNT = 40
PROPOSAL_TEXT = "Stay concise and cite sources.\n" + "\n".join(f"Rule number {n}" for n in range(PROPOSAL_LINE_COUNT)) + "\nAsk before deleting."
SMALL_PROPOSAL_TEXT = "Stay concise and cite sources.\nNever invent numbers.\nAsk before deleting."
POLL_TIMEOUT_MS = 8000
SCROLL_SETTLE_MS = 500
PINNED_NOTE_TOP_TOLERANCE_PX = 2
DIFF_BOX_VIEWPORT_SHARE = 0.6
VIEWPORT_1280 = {"width": 1280, "height": 720}


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name))


@pytest.fixture
def viewport():
    return VIEWPORT_1280


@pytest.fixture
def doc_page(page, hub):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Pinned note demo"}).json()["slug"]
    for n in range(FILLER_SECTION_COUNT):
        page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": f"Filler {n}", "html": FILLER_HTML})
    page.request.put(f"{hub.url}/api/shared-note", data={"doc": slug, "text": NOTE_TEXT})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("[data-pinned-note-toggle]", timeout=POLL_TIMEOUT_MS)
    page.slug = slug
    return page


def propose(page, hub, text):
    page.request.post(f"{hub.url}/api/shared-note/propose", data={"doc": page.slug, "text": text})


def test_pinned_note_visible_at_bottom_and_expands_on_click(doc_page):
    doc_page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    top = doc_page.locator("#pinned-note").evaluate("el => el.getBoundingClientRect().top")
    thread_bar_bottom = doc_page.locator("#thread-bar").evaluate("el => el.getBoundingClientRect().bottom")
    assert abs(top - thread_bar_bottom) <= PINNED_NOTE_TOP_TOLERANCE_PX
    assert "Stay terse" in doc_page.locator("[data-pinned-note-line]").inner_text()
    assert doc_page.locator("[data-pinned-note-full]").count() == 0
    shot(doc_page, "pinned-collapsed-bottom.png")
    doc_page.click("[data-pinned-note-toggle]")
    assert "Ask before deleting" in doc_page.locator("[data-pinned-note-full]").inner_text()
    shot(doc_page, "pinned-expanded-bottom.png")


def test_pending_proposal_is_marked_in_pinned_note(doc_page, hub):
    propose(doc_page, hub, SMALL_PROPOSAL_TEXT)
    doc_page.wait_for_selector("[data-pinned-note-proposal]", timeout=POLL_TIMEOUT_MS)
    doc_page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    assert doc_page.locator("[data-pinned-note-proposal]").is_visible()


def test_diff_box_shows_all_changes_up_to_sixty_percent_height(doc_page, hub):
    propose(doc_page, hub, SMALL_PROPOSAL_TEXT.replace("Never", "Always never"))
    box = doc_page.locator("[data-shared-note-diff-box]")
    box.wait_for(timeout=POLL_TIMEOUT_MS)
    assert box.evaluate("el => el.scrollHeight <= el.clientHeight")
    assert doc_page.locator("[data-shared-note-diff] ins").count() >= 1
    assert doc_page.locator("[data-shared-note-diff] del").count() >= 1
    inserted = " ".join(doc_page.locator("[data-shared-note-diff] ins").all_inner_texts())
    assert "Always" in inserted
    assert "Ask before deleting" not in inserted


def test_long_diff_scrolls_beyond_sixty_percent_and_is_not_covered(doc_page, hub):
    propose(doc_page, hub, PROPOSAL_TEXT)
    box = doc_page.locator("[data-shared-note-diff-box]")
    box.wait_for(timeout=POLL_TIMEOUT_MS)
    box.scroll_into_view_if_needed()
    height = box.evaluate("el => el.getBoundingClientRect().height")
    assert height <= VIEWPORT_1280["height"] * DIFF_BOX_VIEWPORT_SHARE + 1
    assert box.evaluate("el => el.scrollHeight > el.clientHeight")
    left_edge_free = box.evaluate(
        "el => { const r = el.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + 4, r.top + 4); return el.contains(hit); }"
    )
    assert left_edge_free
    shot(doc_page, "proposal-diff-1280.png")


def test_expanded_pinned_note_is_capped_at_forty_percent_and_scrolls(doc_page, hub):
    long_note = "\n\n".join(f"Rule {n}" for n in range(LONG_NOTE_LINE_COUNT))
    doc_page.request.put(f"{hub.url}/api/shared-note", data={"doc": doc_page.slug, "text": long_note})
    doc_page.wait_for_function("document.querySelector('[data-pinned-note-line]').textContent.includes('Rule 0')", timeout=POLL_TIMEOUT_MS)
    doc_page.click("[data-pinned-note-toggle]")
    full = doc_page.locator("[data-pinned-note-full]")
    assert full.evaluate("el => el.getBoundingClientRect().height") <= VIEWPORT_1280["height"] * PINNED_NOTE_VIEWPORT_SHARE + 1
    assert full.evaluate("el => el.scrollHeight > el.clientHeight")


def test_review_click_leaves_section_heading_below_the_bar(doc_page, hub):
    propose(doc_page, hub, SMALL_PROPOSAL_TEXT)
    doc_page.wait_for_selector("[data-pinned-note-proposal]", timeout=POLL_TIMEOUT_MS)
    doc_page.click("[data-pinned-note-toggle]")
    doc_page.click("[data-pinned-note-proposal]")
    doc_page.wait_for_timeout(SCROLL_SETTLE_MS)
    bar_bottom = doc_page.locator("#pinned-note").evaluate("el => el.getBoundingClientRect().bottom")
    heading_top = doc_page.locator('[data-section-id="notatka-wspolna"] .text-xl').evaluate("el => el.getBoundingClientRect().top")
    assert heading_top >= bar_bottom


def test_toggle_keeps_keyboard_focus_and_toggles_repeatedly(doc_page):
    doc_page.focus("[data-pinned-note-toggle]")
    doc_page.keyboard.press("Enter")
    assert doc_page.locator("[data-pinned-note-full]").count() == 1
    assert doc_page.evaluate("document.activeElement.hasAttribute('data-pinned-note-toggle')")
    doc_page.keyboard.press("Enter")
    assert doc_page.locator("[data-pinned-note-full]").count() == 0
    assert doc_page.evaluate("document.activeElement.hasAttribute('data-pinned-note-toggle')")


def test_expanded_pinned_note_is_capped_at_twenty_five_percent_when_narrow(doc_page, hub):
    doc_page.set_viewport_size(NARROW_VIEWPORT)
    long_note = "\n\n".join(f"Rule {n}" for n in range(LONG_NOTE_LINE_COUNT))
    doc_page.request.put(f"{hub.url}/api/shared-note", data={"doc": doc_page.slug, "text": long_note})
    doc_page.wait_for_function("document.querySelector('[data-pinned-note-line]').textContent.includes('Rule 0')", timeout=POLL_TIMEOUT_MS)
    doc_page.click("[data-pinned-note-toggle]")
    full = doc_page.locator("[data-pinned-note-full]")
    assert full.evaluate("el => el.getBoundingClientRect().height") <= NARROW_VIEWPORT["height"] * PINNED_NOTE_NARROW_VIEWPORT_SHARE + 1
    assert full.evaluate("el => el.scrollHeight > el.clientHeight")
