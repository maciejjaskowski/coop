import pytest

from interactive_docs import storage
from seeding import seed_doc

pytestmark = pytest.mark.ui

VIEWPORTS = [(1024, 700), (1280, 720), (1440, 900), (1920, 1080)]
SECTION_TITLES = ["General", "Looks good", "Pricing", "Rollout", "Risks"]
PANEL_VISIBLE_FROM_WIDTH = 1280
TOC_COLLAPSED_KEY = "coop.toc.collapsed"

CONTENT_ELEMENTS_JS = """() => [...document.querySelectorAll(
  '#columns > div, #columns section, #new-section-panel, #status, header h1')]
  .map(e => e.getBoundingClientRect()).filter(r => r.width > 0)
  .map(r => ({left: r.left, right: r.right}))"""


@pytest.fixture
def served_doc(hub):
    slug = seed_doc("Overlap Check", SECTION_TITLES)
    return f"{hub.url}/{slug}/doc.html"


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_contents_panel_does_not_cover_content(
    browser, served_doc, width, height
):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(served_doc)
    page.wait_for_selector("#columns section, #columns > div")
    content = page.evaluate(CONTENT_ELEMENTS_JS)
    panel_visible = page.is_visible("#toc-panel")
    if panel_visible:
        panel_right = page.evaluate("document.getElementById('toc-panel').getBoundingClientRect().right")
        assert all(box["left"] >= panel_right for box in content)
    assert panel_visible == (width >= PANEL_VISIBLE_FROM_WIDTH)
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    assert page.is_visible("#status")


def test_contents_panel_collapse_is_remembered(browser, served_doc):
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(served_doc)
    page.click("#toc-toggle")
    assert not page.is_visible("#toc-panel")
    page.reload()
    assert not page.is_visible("#toc-panel")
    page.click("#toc-toggle")
    assert page.is_visible("#toc-panel")
    assert page.evaluate(f"localStorage.getItem('{TOC_COLLAPSED_KEY}')") == "0"


def test_contents_panel_follows_iframe_width_adr_0045(browser, served_doc):
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.set_content(f'<iframe id="f" src="{served_doc}" style="width:900px;height:700px"></iframe>')
    frame = page.frame_locator("#f")
    frame.locator("#columns").wait_for()
    assert not frame.locator("#toc-panel").is_visible()
    assert frame.locator("#status").is_visible()
