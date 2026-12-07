import re

import pytest
from fastapi.testclient import TestClient

from interactive_docs import messages
from interactive_docs.app import app

pytestmark = pytest.mark.ui

LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
PAGE_PATHS = ["/", "/archive.html", "/{slug}/doc.html"]
PAGE_FAILURES = [
    ("/", "page-messages.js"),
    ("/", "escape-html.js"),
    ("/archive.html", "page-messages.js"),
    ("/archive.html", "escape-html.js"),
    ("/{slug}/doc.html", "purify.min.js"),
    ("/{slug}/doc.html", "escape-html.js"),
]
LANGUAGES = ["en", "pl"]
VIEWPORT_WIDTHS = [1440, 375]
VIEWPORT_HEIGHT = 800
TOUCH_TARGET_PX = 44
MIN_TEXT_CONTRAST = 4.5
BANNER = "#shared-script-error"
BANNER_TEXT = f"{BANNER} p"
BANNER_BUTTON = f"{BANNER} button"
SHARED_SCRIPT_GLOB = "**/{script}"
MIN_FOCUS_RING_CONTRAST = 3
PAGE_HEADING = "h1"
INDEX_LEFT_PANE = "#left-pane"
BANNER_TIMEOUT_MS = 5000
COLORS_JS = """selector => {
  const element = document.querySelector(selector);
  const parse = color => color.match(/[\\d.]+/g).slice(0, 3).map(Number);
  let node = element;
  while (node && getComputedStyle(node).backgroundColor === "rgba(0, 0, 0, 0)") node = node.parentElement;
  return {text: parse(getComputedStyle(element).color), background: parse(getComputedStyle(node).backgroundColor)};
}"""
ACTIVE_MATCHES_JS = "selector => document.activeElement.matches(selector)"
FOCUS_RING_JS = """selector => getComputedStyle(document.querySelector(selector)).boxShadow"""
OVERFLOW_JS = """() => ({scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth})"""
CSS_COLOR = re.compile(r"rgba?\(([^)]+)\)")
FOCUS_RING_COLOR_INDEX = 1
SRGB_LINEAR_THRESHOLD = 0.03928
SRGB_LINEAR_DIVISOR = 12.92
SRGB_GAMMA_OFFSET = 0.055
SRGB_GAMMA_SCALE = 1.055
SRGB_GAMMA_EXPONENT = 2.4
LUMINANCE_RED = 0.2126
LUMINANCE_GREEN = 0.7152
LUMINANCE_BLUE = 0.0722
CONTRAST_FLARE = 0.05
RECT_JS = """selector => {
  const box = document.querySelector(selector).getBoundingClientRect();
  return {top: box.top, bottom: box.bottom};
}"""
FAILING_SCRIPT_ON_EVERY_PAGE = "escape-html.js"
BOX_JS = """selector => {
  const box = document.querySelector(selector).getBoundingClientRect();
  return {width: box.width, height: box.height, right: box.right, left: box.left};
}"""


def linear(channel):
    value = channel / 255
    if value <= SRGB_LINEAR_THRESHOLD:
        return value / SRGB_LINEAR_DIVISOR
    return ((value + SRGB_GAMMA_OFFSET) / SRGB_GAMMA_SCALE) ** SRGB_GAMMA_EXPONENT


def luminance(rgb):
    red, green, blue = (linear(c) for c in rgb)
    return LUMINANCE_RED * red + LUMINANCE_GREEN * green + LUMINANCE_BLUE * blue


def contrast_ratio(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + CONTRAST_FLARE) / (darker + CONTRAST_FLARE)


@pytest.fixture
def failing_page(page, hub):
    slug = TestClient(app).post("/api/docs", json={"title": "Failing Script"}).json()["slug"]

    def open_page(page_path, language, width, failing_script):
        page.route(SHARED_SCRIPT_GLOB.format(script=failing_script), lambda route: route.abort())
        page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
        page.add_init_script(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
        page.goto(hub.url + page_path.format(slug=slug), wait_until="load")
        page.wait_for_selector(BANNER, timeout=BANNER_TIMEOUT_MS)
        return page

    return open_page


@pytest.mark.parametrize("width", VIEWPORT_WIDTHS)
@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize(("page_path", "failing_script"), PAGE_FAILURES)
def test_failed_shared_script_shows_a_visible_translated_error_with_a_reload_button(
    failing_page, page_path, failing_script, language, width
):
    page = failing_page(page_path, language, width, failing_script)
    catalog = messages.load_catalogs()[language]

    assert page.get_attribute(BANNER, "role") == "alert"
    assert page.locator(BANNER_TEXT).is_visible()
    assert page.inner_text(BANNER_TEXT) == catalog["page.shared_script_failed"]
    assert page.inner_text(BANNER_BUTTON) == catalog["page.shared_script_reload"]
    button = page.evaluate(BOX_JS, BANNER_BUTTON)
    assert button["height"] >= TOUCH_TARGET_PX
    assert button["width"] >= TOUCH_TARGET_PX
    banner = page.evaluate(BOX_JS, BANNER)
    assert banner["left"] >= 0
    assert banner["right"] <= width


@pytest.mark.parametrize("width", VIEWPORT_WIDTHS)
@pytest.mark.parametrize("page_path", PAGE_PATHS)
def test_error_banner_covers_no_page_content_and_adds_no_horizontal_overflow(failing_page, page_path, width):
    page = failing_page(page_path, LANGUAGES[0], width, FAILING_SCRIPT_ON_EVERY_PAGE)

    banner = page.evaluate(RECT_JS, BANNER)
    heading = page.evaluate(RECT_JS, PAGE_HEADING)
    overflow = page.evaluate(OVERFLOW_JS)

    assert heading["top"] >= banner["bottom"]
    assert overflow["scroll"] <= overflow["client"]


@pytest.mark.parametrize("width", VIEWPORT_WIDTHS)
def test_index_panes_stay_inside_the_viewport_below_the_error_banner(failing_page, width):
    page = failing_page(PAGE_PATHS[0], LANGUAGES[0], width, FAILING_SCRIPT_ON_EVERY_PAGE)

    pane = page.evaluate(RECT_JS, INDEX_LEFT_PANE)

    assert pane["bottom"] <= VIEWPORT_HEIGHT


def test_reload_button_shows_a_focus_ring_that_contrasts_with_the_banner(failing_page):
    page = failing_page(PAGE_PATHS[0], LANGUAGES[0], VIEWPORT_WIDTHS[0], FAILING_SCRIPT_ON_EVERY_PAGE)
    page.keyboard.press("Tab")
    assert page.evaluate(ACTIVE_MATCHES_JS, BANNER_BUTTON)

    shadow = page.evaluate(FOCUS_RING_JS, BANNER_BUTTON)
    ring = [[float(channel) for channel in match.split(",")[:3]] for match in CSS_COLOR.findall(shadow)]
    banner_background = page.evaluate(COLORS_JS, BANNER)["background"]

    assert len(ring) > FOCUS_RING_COLOR_INDEX
    assert contrast_ratio(ring[FOCUS_RING_COLOR_INDEX], banner_background) >= MIN_FOCUS_RING_CONTRAST


@pytest.mark.parametrize("selector", [BANNER_TEXT, BANNER_BUTTON])
def test_error_banner_text_keeps_aa_contrast(failing_page, selector):
    page = failing_page(PAGE_PATHS[0], LANGUAGES[0], VIEWPORT_WIDTHS[0], FAILING_SCRIPT_ON_EVERY_PAGE)

    colors = page.evaluate(COLORS_JS, selector)

    assert contrast_ratio(colors["text"], colors["background"]) >= MIN_TEXT_CONTRAST


def test_reload_button_reloads_the_page(failing_page):
    page = failing_page(PAGE_PATHS[0], LANGUAGES[0], VIEWPORT_WIDTHS[0], FAILING_SCRIPT_ON_EVERY_PAGE)
    page.evaluate("window.reloadMarker = true")

    with page.expect_navigation():
        page.click(BANNER_BUTTON)

    assert page.evaluate("window.reloadMarker") is None
