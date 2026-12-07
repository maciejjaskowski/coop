import json

import pytest

from seeding import seed_doc

pytestmark = pytest.mark.ui

TAB_ID = "wide-tab"
TAB_TITLE = "Wide tab"
PHONE_VIEWPORT = {"width": 375, "height": 800}
DOC_TITLE = "Wide table"
SECTION_TITLES = ["Matrix"]
WIDE_CELL_COUNT = 12
WIDE_CELL_TEXT = "x" * 40
SUBPIXEL_TOLERANCE_PX = 1
CARD = "#columns article[data-section-id]"
SECTION_CONTENT = f"{CARD} .prose:has(table)"
COLUMNS_ROW = "#columns"
COLUMNS_ROW_SCROLLER = "#columns >> xpath=.."
OVERFLOW_SCRIPT = "el => el.scrollWidth - el.clientWidth"
PAGE_OVERFLOW_SCRIPT = "document.documentElement.scrollWidth - window.innerWidth"
OVERFLOW_X_SCRIPT = "el => getComputedStyle(el).overflowX"
SCROLLING_OVERFLOW = "auto"
RIGHT_EDGE_SCRIPT = "el => el.getBoundingClientRect().right"


def wide_table_html(title):
    cells = "".join(f"<td>{WIDE_CELL_TEXT}{i}</td>" for i in range(WIDE_CELL_COUNT))
    return f"<table><caption>{title}</caption><tr>{cells}</tr></table>"


@pytest.fixture
def viewport():
    return PHONE_VIEWPORT


@pytest.fixture
def opened(page, hub):
    slug = seed_doc(DOC_TITLE, SECTION_TITLES, wide_table_html)
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(SECTION_CONTENT).first.wait_for(state="attached")
    return page


@pytest.fixture
def opened_in_tab_pane(page, hub, tmp_path):
    slug = seed_doc(DOC_TITLE, SECTION_TITLES)
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["tabs"] = [{"id": TAB_ID, "title": TAB_TITLE, "html": wide_table_html(TAB_TITLE)}]
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(SECTION_CONTENT).first.wait_for(state="attached")
    return page


def test_wide_table_does_not_make_the_columns_row_scroll(opened):
    assert opened.locator(COLUMNS_ROW_SCROLLER).evaluate(OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
    assert opened.evaluate(PAGE_OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX


def test_section_card_stays_inside_the_columns_row(opened):
    card_right = opened.locator(CARD).first.evaluate(RIGHT_EDGE_SCRIPT)
    row_right = opened.locator(COLUMNS_ROW).evaluate(RIGHT_EDGE_SCRIPT)
    assert card_right <= row_right + SUBPIXEL_TOLERANCE_PX


def test_wide_table_scrolls_inside_the_section_content(opened):
    content = opened.locator(SECTION_CONTENT).first
    assert content.evaluate(OVERFLOW_X_SCRIPT) == SCROLLING_OVERFLOW
    assert content.evaluate(OVERFLOW_SCRIPT) > SUBPIXEL_TOLERANCE_PX


def test_wide_table_scrolls_inside_the_tab_pane_content(opened_in_tab_pane):
    content = opened_in_tab_pane.locator(SECTION_CONTENT).first
    assert content.evaluate(OVERFLOW_X_SCRIPT) == SCROLLING_OVERFLOW
    assert content.evaluate(OVERFLOW_SCRIPT) > SUBPIXEL_TOLERANCE_PX
    assert opened_in_tab_pane.evaluate(PAGE_OVERFLOW_SCRIPT) <= SUBPIXEL_TOLERANCE_PX
