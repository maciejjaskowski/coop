import pytest

from seeding import seed_doc

pytestmark = pytest.mark.ui

MAX_READING_LINE_CHARS = 100
READING_LINE_ROUNDING_CHARS = 0.5
READING_LINE_PROBE_CHARS = 100
PARAGRAPH_COUNT = 12
SENTENCE = "The quick brown fox jumps over the lazy dog and keeps running. "
SENTENCE_REPEATS = 6
UNBROKEN_STRING_LENGTH = 400
MIN_SPLIT_DISTANCE_PX = 100
MAX_COLUMN_GAP_PX = 64
SECTION_TITLE = "Pricing"
WIDE_VIEWPORT = (1920, 1080)
WIDE_VIEWPORTS = [(1536, 864), WIDE_VIEWPORT, (2560, 1440)]
NARROW_VIEWPORTS = [(375, 700), (768, 900), (1440, 900)]
ADDED_COLUMN_TITLE = "Second"
STRADDLING_BLOCK_COUNT = 5
LIST_ITEM_REPEATS = 2
LIST_ITEMS_PER_LIST = 3
EXPECTED_COLUMN_COUNT = 2
UNFRAGMENTED_RECT_COUNT = 1

SECTION_PROSE = f"#columns details:has(summary:has-text('{SECTION_TITLE}')) .prose"
LONG_HTML = "".join(f"<p>{SENTENCE * SENTENCE_REPEATS}</p>" for _ in range(PARAGRAPH_COUNT))
UNBROKEN_HTML = f"<p>{'x' * UNBROKEN_STRING_LENGTH}</p>" + LONG_HTML
SHORT_HTML = f"<p>{SENTENCE}</p><p>{SENTENCE}</p>"

LIST_ITEMS_HTML = "".join(f"<li>{SENTENCE * LIST_ITEM_REPEATS}</li>" for _ in range(LIST_ITEMS_PER_LIST))
BLOCK_HTML_BY_TAG = {
    "p": f"<p>{SENTENCE * SENTENCE_REPEATS}</p>",
    "blockquote": f"<blockquote>{SENTENCE * SENTENCE_REPEATS}</blockquote>",
    "ul": f"<ul>{LIST_ITEMS_HTML}</ul>",
    "ol": f"<ol>{LIST_ITEMS_HTML}</ol>",
}
FRAGMENT_COUNTS_JS = """(body, tag) => ({
  columns: new Set([...body.children].map(child => Math.round(child.getBoundingClientRect().left))).size,
  fragments: [...body.querySelectorAll(`:scope > ${tag}`)].map(block => block.getClientRects().length),
})"""

PARAGRAPH_GEOMETRY_JS = """(body) => {
  const probeChars = __PROBE_CHARS__;
  const paragraphs = [...body.querySelectorAll(':scope > p')];
  const rects = paragraphs.map(p => p.getBoundingClientRect());
  const probe = document.createElement('div');
  probe.style.cssText = `width:${probeChars}ch;height:0;overflow:hidden`;
  paragraphs[0].appendChild(probe);
  const probeWidth = probe.getBoundingClientRect().width;
  probe.remove();
  return {
    lefts: [...new Set(rects.map(r => Math.round(r.left)))],
    gapPx: Math.min(...rects.filter(r => r.left > rects[0].left + 1).map(r => r.left)) - Math.max(...rects.filter(r => r.left <= rects[0].left + 1).map(r => r.right)),
    maxLineChars: Math.max(...rects.map(r => r.width / probeWidth * probeChars)),
    clipped: paragraphs.filter(p => p.scrollWidth > p.clientWidth).length,
    overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
  };
}"""


def geometry_at(browser, hub, section_html, viewport, add_column=False):
    slug = seed_doc("Card Width", [SECTION_TITLE], lambda _title: section_html)
    width, height = viewport
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(f"{SECTION_PROSE} p")
    if add_column:
        page.once("dialog", lambda dialog: dialog.accept(ADDED_COLUMN_TITLE))
        page.click("#add-column-right")
        page.wait_for_function("document.querySelectorAll('#columns .column').length === 2")
    return page.locator(SECTION_PROSE).evaluate(PARAGRAPH_GEOMETRY_JS.replace("__PROBE_CHARS__", str(READING_LINE_PROBE_CHARS)))


@pytest.mark.parametrize("viewport", WIDE_VIEWPORTS)
def test_long_prose_is_in_two_columns_within_reading_line(browser, hub, viewport):
    geometry = geometry_at(browser, hub, LONG_HTML, viewport)
    assert len(geometry["lefts"]) == 2
    assert max(geometry["lefts"]) - min(geometry["lefts"]) >= MIN_SPLIT_DISTANCE_PX
    assert geometry["maxLineChars"] <= MAX_READING_LINE_CHARS + READING_LINE_ROUNDING_CHARS
    assert not geometry["overflow"]


@pytest.mark.parametrize("viewport", WIDE_VIEWPORTS)
def test_column_gap_stays_constant_at_every_wide_width(browser, hub, viewport):
    geometry = geometry_at(browser, hub, LONG_HTML, viewport)
    assert geometry["gapPx"] <= MAX_COLUMN_GAP_PX


@pytest.mark.parametrize("viewport", WIDE_VIEWPORTS)
def test_unbroken_string_wraps_inside_its_column(browser, hub, viewport):
    geometry = geometry_at(browser, hub, UNBROKEN_HTML, viewport)
    assert geometry["clipped"] == 0
    assert len(geometry["lefts"]) == 2


def test_short_prose_stays_in_one_column_at_1920(browser, hub):
    geometry = geometry_at(browser, hub, SHORT_HTML, WIDE_VIEWPORT)
    assert len(geometry["lefts"]) == 1


def test_narrow_card_of_a_two_column_board_stays_one_column(browser, hub):
    geometry = geometry_at(browser, hub, LONG_HTML, WIDE_VIEWPORT, add_column=True)
    assert len(geometry["lefts"]) == 1


@pytest.mark.parametrize("viewport", NARROW_VIEWPORTS)
def test_prose_stays_one_column_in_a_narrow_card(browser, hub, viewport):
    geometry = geometry_at(browser, hub, LONG_HTML, viewport)
    assert len(geometry["lefts"]) == 1
    assert not geometry["overflow"]


@pytest.mark.parametrize("tag", BLOCK_HTML_BY_TAG)
def test_block_that_would_straddle_the_column_break_stays_whole_in_one_column(browser, hub, tag):
    slug = seed_doc("Card Width", [SECTION_TITLE], lambda _title: BLOCK_HTML_BY_TAG[tag] * STRADDLING_BLOCK_COUNT)
    width, height = WIDE_VIEWPORT
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(f"{SECTION_PROSE} {tag}")
    counts = page.locator(SECTION_PROSE).evaluate(FRAGMENT_COUNTS_JS, tag)
    assert counts["columns"] == EXPECTED_COLUMN_COUNT
    assert counts["fragments"] == [UNFRAGMENTED_RECT_COUNT] * STRADDLING_BLOCK_COUNT
