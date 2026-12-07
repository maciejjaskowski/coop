"""ADR 0054: the search box placeholder is a catalog string that fits the box at xl widths with a long title."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
VIEWPORT_HEIGHT = 900
XL_WIDTHS = (1280, 1440)
SCREENSHOT_WIDTHS = (375, 768, 1280, 1440)
LONG_TITLE_SENTENCE = "A very long thread title that keeps growing until it would take all of the header row "
LONG_TITLE_REPEAT_COUNT = 3
LONG_TITLE = LONG_TITLE_SENTENCE * LONG_TITLE_REPEAT_COUNT
SEARCH_BOX = "#thread-search-input"
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
POLISH_PLACEHOLDER = "Szukaj (/)"
POLISH_ARIA_LABEL = "Szukaj w tym wątku"
SCREENSHOT_DIR = os.environ.get("SEARCH_BOX_SHOTS_DIR")
TEXT_WIDTH_OF_PLACEHOLDER = """box => {
  const style = getComputedStyle(box);
  const context = document.createElement("canvas").getContext("2d");
  context.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
  return context.measureText(box.placeholder).width;
}"""
INNER_WIDTH = """box => {
  const style = getComputedStyle(box);
  return box.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
}"""
BOX_FITS_VIEWPORT = "box => box.getBoundingClientRect().right <= document.documentElement.clientWidth"


@pytest.fixture
def opened(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": LONG_TITLE}).json()["slug"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(SEARCH_BOX, timeout=RENDER_TIMEOUT_MS)
    return page


def at_width(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    return page.locator(SEARCH_BOX)


@pytest.mark.parametrize("width", XL_WIDTHS)
def test_placeholder_fits_the_search_box_with_a_long_title(opened, width):
    box = at_width(opened, width)

    assert box.evaluate(TEXT_WIDTH_OF_PLACEHOLDER) <= box.evaluate(INNER_WIDTH)


@pytest.mark.parametrize("width", XL_WIDTHS)
def test_placeholder_in_polish_fits_the_search_box_with_a_long_title(opened, width):
    box = at_width(opened, width)
    opened.click(POLISH_BUTTON)

    assert box.get_attribute("placeholder") == POLISH_PLACEHOLDER
    assert box.evaluate(TEXT_WIDTH_OF_PLACEHOLDER) <= box.evaluate(INNER_WIDTH)


def test_search_box_aria_label_in_polish_comes_from_the_catalog(opened):
    opened.click(POLISH_BUTTON)

    assert opened.locator(SEARCH_BOX).get_attribute("aria-label") == POLISH_ARIA_LABEL


def test_search_box_stays_inside_the_viewport_at_every_width(opened):
    for width in SCREENSHOT_WIDTHS:
        assert at_width(opened, width).evaluate(BOX_FITS_VIEWPORT)


@pytest.mark.skipif(not SCREENSHOT_DIR, reason="SEARCH_BOX_SHOTS_DIR not set")
@pytest.mark.parametrize("width", SCREENSHOT_WIDTHS)
def test_screenshot_search_box_with_long_title(opened, width):
    at_width(opened, width)
    Path(SCREENSHOT_DIR).mkdir(parents=True, exist_ok=True)
    opened.screenshot(path=str(Path(SCREENSHOT_DIR) / f"after-{width}.png"))
