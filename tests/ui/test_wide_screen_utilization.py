import pytest

from seeding import seed_doc

pytestmark = pytest.mark.ui

VIEWPORTS = [(375, 700), (768, 900), (1024, 700), (1280, 720), (1440, 900), (1920, 1080)]
LAYOUT_ALL_WIDTHS = [(1024, 700), (1280, 720), (1440, 900), (1920, 1080)]
MIN_USED_WIDTH_RATIO = 0.9
MAX_OUTER_GUTTER_PX = 16
MAX_READING_LINE_CHARS = 100
READING_LINE_ROUNDING_CHARS = 0.5
LONG_SENTENCE = "The quick brown fox jumps over the lazy dog and keeps running. "
LONG_PARAGRAPH_REPEATS = 40

CONTENT_EDGES_JS = """() => {
  const boxes = [...document.querySelectorAll('#toc-panel, #columns, #new-section-panel, header')]
    .map(e => e.getBoundingClientRect()).filter(r => r.width > 0);
  return {left: Math.min(...boxes.map(r => r.left)), right: Math.max(...boxes.map(r => r.right))};
}"""

PROSE_CHARS_PER_LINE_JS = """() => {
  const p = document.querySelector('#columns .prose > p');
  const probe = document.createElement('div');
  probe.style.cssText = 'width:100ch;height:0;overflow:hidden';
  p.appendChild(probe);
  const hundredChars = probe.getBoundingClientRect().width;
  probe.remove();
  return p.getBoundingClientRect().width / hundredChars * 100;
}"""

LONG_PARAGRAPH_HTML = f"<p>{LONG_SENTENCE * LONG_PARAGRAPH_REPEATS}</p>"


@pytest.fixture
def served_doc(hub):
    slug = seed_doc("Width Check", ["General", "Pricing", "Rollout"], lambda _title: LONG_PARAGRAPH_HTML)
    return f"{hub.url}/{slug}/doc.html"


def open_doc(browser, url, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(url)
    page.wait_for_selector("#columns section, #columns > div")
    return page


@pytest.mark.parametrize("width,height", LAYOUT_ALL_WIDTHS)
def test_content_uses_at_least_90_percent_of_the_width(browser, served_doc, width, height):
    page = open_doc(browser, served_doc, width, height)
    edges = page.evaluate(CONTENT_EDGES_JS)
    assert (edges["right"] - edges["left"]) / width >= MIN_USED_WIDTH_RATIO


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_outer_gutters_are_at_most_16px(browser, served_doc, width, height):
    page = open_doc(browser, served_doc, width, height)
    edges = page.evaluate(CONTENT_EDGES_JS)
    assert edges["left"] <= MAX_OUTER_GUTTER_PX
    assert width - edges["right"] <= MAX_OUTER_GUTTER_PX
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_add_column_buttons_take_no_side_gutter(browser, served_doc, width, height):
    page = open_doc(browser, served_doc, width, height)
    columns = page.locator("#columns").bounding_box()
    for button_id in ("#add-column-left", "#add-column-right"):
        box = page.locator(button_id).bounding_box()
        assert box["x"] + box["width"] <= columns["x"] or box["x"] >= columns["x"] + columns["width"] or (
            box["y"] + box["height"] <= columns["y"]
        )
        assert box["height"] >= 24 and box["width"] >= 24


@pytest.mark.parametrize("width,height", [(1440, 900), (1920, 1080)])
def test_reading_line_stays_within_100_characters(browser, served_doc, width, height):
    page = open_doc(browser, served_doc, width, height)
    assert page.evaluate(PROSE_CHARS_PER_LINE_JS) <= MAX_READING_LINE_CHARS + READING_LINE_ROUNDING_CHARS


def test_added_column_still_works_beside_the_toolbar_buttons(browser, served_doc):
    page = open_doc(browser, served_doc, 1440, 900)
    page.once("dialog", lambda dialog: dialog.accept("Second"))
    page.click("#add-column-right")
    page.wait_for_function("document.querySelectorAll('#columns .column').length === 2")
