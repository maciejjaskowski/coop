"""ADR 0051 and Contrast principle: small text controls keep WCAG AA contrast against their background."""

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
MIN_TEXT_CONTRAST = 4.5
PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
TAG_EDITOR_TOGGLE = "button:text-is('+tag')"
TAG_INPUT = "form[id^='tag-editor-'] input[type=text]"
PUT_ON_HOVER = "hover"
PUT_ON_FOCUS = "focus"
NEW_ACTION_BUTTON = "button:text-is('+ new action')"
EDIT_ACTION_BUTTON = "button:text-is('✎edit')"
DEFAULT_SECTION_HINT = ".default-section-hint"
SECTION_BODY_HTML = "<p>Body</p>"
ACTION = {"scope": "doc", "id": "ok", "label": "Looks good", "text": "Looks good"}
FAINT_PARAGRAPH = '<p id="faint" style="color:rgba(0,0,0,0.1);background:#fff">x</p>'
TEXT_AND_BACKGROUND = """(element, pseudo) => {
  const parse = c => { const v = c.match(/[\\d.]+/g).map(Number); return v.length < 4 ? [...v, 1] : v; };
  const over = (top, bottom) => {
    const alpha = top[3] + bottom[3] * (1 - top[3]);
    const mix = i => (top[i] * top[3] + bottom[i] * bottom[3] * (1 - top[3])) / alpha;
    return [mix(0), mix(1), mix(2), alpha];
  };
  const layers = [];
  for (let node = element; node; node = node.parentElement) layers.push(parse(getComputedStyle(node).backgroundColor));
  const background = layers.reduceRight((below, layer) => over(layer, below), [255, 255, 255, 1]);
  const text = over(parse(getComputedStyle(element, pseudo).color), background);
  return {text: text.slice(0, 3), background: background.slice(0, 3)};
}"""


def linear(channel):
    value = channel / 255
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    red, green, blue = (linear(c) for c in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.fixture
def opened(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tags"}).json()["slug"]
    page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": "Real", "html": SECTION_BODY_HTML})
    page.request.post(f"{hub.url}/api/actions", data={**ACTION, "doc": slug})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAG_EDITOR_TOGGLE, timeout=RENDER_TIMEOUT_MS)
    return page


def open_tag_editor_for_input(page, selector):
    if selector == TAG_INPUT:
        page.locator(TAG_EDITOR_TOGGLE).first.click()
        page.locator(TAG_INPUT).first.wait_for(state="visible", timeout=RENDER_TIMEOUT_MS)


def put_in_state(page, selector, state):
    target = page.locator(selector).locator("visible=true").first
    if state == PUT_ON_HOVER:
        target.hover()
    else:
        target.focus()


def measured_contrast(page, selector, pseudo=None):
    colours = page.locator(selector).first.evaluate(TEXT_AND_BACKGROUND, pseudo)
    return contrast_ratio(colours["text"], colours["background"])


@pytest.mark.parametrize("width", [PHONE_WIDTH, TABLET_WIDTH, DESKTOP_WIDTH])
@pytest.mark.parametrize(
    "selector,pseudo",
    [
        (TAG_EDITOR_TOGGLE, None),
        (NEW_ACTION_BUTTON, None),
        (EDIT_ACTION_BUTTON, None),
        (DEFAULT_SECTION_HINT, None),
        (TAG_INPUT, "::placeholder"),
    ],
)
def test_small_text_meets_aa_contrast(opened, width, selector, pseudo):
    opened.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})

    assert measured_contrast(opened, selector, pseudo) >= MIN_TEXT_CONTRAST


@pytest.mark.parametrize("state", [PUT_ON_HOVER, PUT_ON_FOCUS])
@pytest.mark.parametrize("width", [PHONE_WIDTH, DESKTOP_WIDTH])
@pytest.mark.parametrize(
    "selector,pseudo",
    [
        (TAG_EDITOR_TOGGLE, None),
        (NEW_ACTION_BUTTON, None),
        (EDIT_ACTION_BUTTON, None),
        (DEFAULT_SECTION_HINT, None),
        (TAG_INPUT, "::placeholder"),
    ],
)
def test_small_text_keeps_aa_contrast_when_hovered_or_focused(opened, width, selector, pseudo, state):
    opened.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    open_tag_editor_for_input(opened, selector)
    put_in_state(opened, selector, state)

    visible_selector = f"{selector} >> visible=true"
    assert measured_contrast(opened, visible_selector, pseudo) >= MIN_TEXT_CONTRAST


def test_contrast_helper_blends_alpha_colours(opened):
    opened.evaluate("html => document.body.insertAdjacentHTML('beforeend', html)", FAINT_PARAGRAPH)

    assert measured_contrast(opened, "#faint") < MIN_TEXT_CONTRAST
