"""ADR 0051: a very long tag stays inside the section card and the contents panel."""

import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
LONG_TAG_LENGTH = 200
LONG_TAG = "a" * LONG_TAG_LENGTH
PHONE_WIDTH = 375
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 900
WIDTHS = [PHONE_WIDTH, DESKTOP_WIDTH]
SUBPIXEL_TOLERANCE_PX = 1
CHIP = "#columns [data-tag-chip]"
CARD = "#columns article[data-section-id]"
TAG_EDITOR_TOGGLE = "button:has-text('+tag')"
EDGES_SCRIPT = "el => { const r = el.getBoundingClientRect(); return {left: r.left, right: r.right}; }"
OVERFLOW_SCRIPT = "el => el.scrollWidth - el.clientWidth"
PAGE_OVERFLOW_SCRIPT = "document.documentElement.scrollWidth - window.innerWidth"


def open_doc_with_tag(hub, tmp_path, page, tag):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["tags"] = [tag]
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)


@pytest.mark.parametrize("width", WIDTHS)
def test_long_tag_is_fully_visible_inside_the_section_card(hub, tmp_path, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    open_doc_with_tag(hub, tmp_path, page, LONG_TAG)
    chip = page.locator(CHIP).first
    card = page.locator(CARD).first
    chip_edges = chip.evaluate(EDGES_SCRIPT)
    card_edges = card.evaluate(EDGES_SCRIPT)
    assert chip.inner_text() == LONG_TAG
    assert chip_edges["right"] <= card_edges["right"] + SUBPIXEL_TOLERANCE_PX
    assert chip_edges["left"] >= card_edges["left"] - SUBPIXEL_TOLERANCE_PX
    assert chip.evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX


@pytest.mark.parametrize("width", WIDTHS)
def test_long_tag_does_not_widen_the_section_card(hub, tmp_path, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    open_doc_with_tag(hub, tmp_path, page, LONG_TAG)
    card = page.locator(CARD).first
    assert card.evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
    assert card.locator("summary").first.evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
    assert page.evaluate(PAGE_OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX


TOC_PANEL = "#toc-panel"
TOC_CHIP = "#toc [data-toc-tag-chip]"
TOC_NAV = "#toc"


def test_long_tag_is_fully_visible_inside_the_contents_panel(hub, tmp_path, page):
    page.set_viewport_size({"width": DESKTOP_WIDTH, "height": VIEWPORT_HEIGHT})
    open_doc_with_tag(hub, tmp_path, page, LONG_TAG)
    chip = page.locator(TOC_CHIP).first
    chip.wait_for(timeout=RENDER_TIMEOUT_MS)
    panel_edges = page.locator(TOC_PANEL).evaluate(EDGES_SCRIPT)
    chip_edges = chip.evaluate(EDGES_SCRIPT)
    assert chip.inner_text() == LONG_TAG
    assert chip_edges["right"] <= panel_edges["right"] + SUBPIXEL_TOLERANCE_PX
    assert chip_edges["left"] >= panel_edges["left"] - SUBPIXEL_TOLERANCE_PX
    assert chip.evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX


def test_long_tag_does_not_widen_the_contents_panel(hub, tmp_path, page):
    page.set_viewport_size({"width": DESKTOP_WIDTH, "height": VIEWPORT_HEIGHT})
    open_doc_with_tag(hub, tmp_path, page, LONG_TAG)
    page.locator(TOC_CHIP).first.wait_for(timeout=RENDER_TIMEOUT_MS)
    assert page.locator(TOC_NAV).evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
    assert page.locator(TOC_PANEL).evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
    assert page.evaluate(PAGE_OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
