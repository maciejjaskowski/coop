import json

import pytest

from interactive_docs import storage
from seeding import COMMENT_BOX

pytestmark = pytest.mark.ui

MANY_LINES = "\n".join(f"line {number}" for number in range(25))
TEN_LINES = "\n".join(f"line {number}" for number in range(10))
SPACER_HEIGHT_PX = 3000


@pytest.fixture
def slug(page, hub):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Grow"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.locator(COMMENT_BOX).first.wait_for()
    return created


@pytest.fixture
def comment_box(page, slug):
    return page.locator(COMMENT_BOX).first


def box_height(box):
    return box.evaluate("e => e.offsetHeight")


def test_box_with_25_lines_is_capped_at_the_viewport_fraction_and_scrolls_inside(page, comment_box):
    fraction = page.evaluate("COMMENT_BOX_MAX_VIEWPORT_FRACTION")

    comment_box.fill(MANY_LINES)
    comment_box.dispatch_event("input")
    height, scroll_height, client_height = comment_box.evaluate(
        "e => [e.offsetHeight, e.scrollHeight, e.clientHeight]"
    )

    assert height == pytest.approx(page.viewport_size["height"] * fraction, abs=1)
    assert scroll_height > client_height


def test_box_with_a_few_lines_shows_all_of_them_without_scrolling(comment_box):
    comment_box.fill(TEN_LINES)
    comment_box.dispatch_event("input")

    client_height, scroll_height = comment_box.evaluate("e => [e.clientHeight, e.scrollHeight]")

    assert client_height >= scroll_height


def test_box_returns_to_minimum_height_when_text_is_deleted(comment_box):
    minimum = box_height(comment_box)
    comment_box.fill(MANY_LINES)
    comment_box.dispatch_event("input")

    comment_box.fill("")
    comment_box.dispatch_event("input")

    assert box_height(comment_box) == minimum


def test_page_scroll_position_does_not_move_while_typing(page, comment_box):
    page.evaluate(
        "h => { const s = document.createElement('div'); s.style.height = h + 'px'; document.body.appendChild(s); }",
        SPACER_HEIGHT_PX,
    )
    comment_box.evaluate("e => window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 100)")
    comment_box.click()
    before = page.evaluate("scrollY")

    for _ in range(8):
        comment_box.press("Enter")
        comment_box.type("x")

    assert page.evaluate("scrollY") == before


def test_box_returns_to_minimum_height_after_send(comment_box):
    minimum = box_height(comment_box)
    comment_box.fill(TEN_LINES)
    comment_box.dispatch_event("input")

    comment_box.press("Control+Enter")

    comment_box.page.wait_for_function(
        "([sel, min]) => document.querySelector(sel).offsetHeight === min", arg=[COMMENT_BOX, minimum]
    )


def test_unsent_draft_keeps_its_height_after_the_section_is_rebuilt(page, slug, comment_box):
    comment_box.fill(TEN_LINES)
    comment_box.dispatch_event("input")
    grown = box_height(comment_box)
    comment_box.evaluate("e => { e.blur(); e.dataset.stale = 'true'; }")

    state_file = storage.DATA_DIR / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["version"] += 1
    state["sections"][0]["html"] = "<p>changed by the agent</p>"
    state_file.write_text(json.dumps(state))
    page.wait_for_function(f"() => !document.querySelector(\"{COMMENT_BOX}\").dataset.stale")

    assert box_height(page.locator(COMMENT_BOX).first) == grown
    assert page.locator(COMMENT_BOX).first.input_value() == TEN_LINES
