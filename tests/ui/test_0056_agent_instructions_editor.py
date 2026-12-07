"""ADR 0056: the owner edits, activates and compares agent instruction variants in the thread page."""

import json
import os
from pathlib import Path

import pytest

from interactive_docs import storage

pytestmark = [pytest.mark.ui, pytest.mark.usefixtures("sensitive_mode_off")]

SHOTS_DIR = os.environ.get("INSTRUCTIONS_SHOTS_DIR")
LANGUAGE_STORAGE_KEY = "interactive-doc-lang"
TOGGLE = "#agent-instructions-toggle"
PANEL = "#agent-instructions-panel"
NEW_VARIANT = "#instr-new"
SAVE = "#instr-save"
NAME = "#instr-name"
TEXT = "#instr-text"
MAKE_ACTIVE = "#instr-make-active"
DELETE = "#instr-delete"
STATUS = "#agent-instructions-status"
DIFF = "#agent-instructions-diff"
ACTIVE_BADGE = "[data-active-badge]"
VARIANT_BUTTON = "button[data-variant-id]"
WAIT_MS = 15000
TOUCH_MIN_PX = 44
SUBPIXEL_PX = 1
VIEWPORTS = {"phone": (375, 900), "tablet": (768, 900), "desktop": (1440, 900)}
PHONE_WIDTH_PX = 375
HOSTILE_NAME = "<img src=x onerror=window.__pwned=1>"
LIMIT_HINT = "#instr-limit-hint"
MIN_TEXT_CONTRAST = 4.5
OVERFLOW_VIEWPORT_WIDTHS = [375, 768, 1280, 1440]
OVERFLOW_VIEWPORT_HEIGHT = 900
SAVED = {"en": "Saved", "pl": "Zapisano"}
TOGGLE_LABEL = {"en": "Agent instructions", "pl": "Instrukcje dla agenta"}


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name), full_page=True)


@pytest.fixture
def slug(hub, page):
    return page.request.post(f"{hub.url}/api/docs", data={"title": "Instructions"}).json()["slug"]


def open_panel(hub, page, slug, language="en"):
    page.add_init_script(f"localStorage.setItem('{LANGUAGE_STORAGE_KEY}', '{language}')")
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.click(TOGGLE)
    page.wait_for_selector(NEW_VARIANT, timeout=WAIT_MS)


def stored(hub, page, slug):
    return page.request.get(f"{hub.url}/api/agent-instructions", params={"doc": slug}).json()


def add_variant(page, name, text):
    page.click(NEW_VARIANT)
    page.fill(NAME, name)
    page.fill(TEXT, text)


def control_lines(slug):
    lines = (storage.DATA_DIR / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if '"agent_instructions_changed"' in line]


def test_0056_owner_saves_a_variant_and_it_becomes_the_active_one(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "Terse", "Be terse.")
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    body = stored(hub, page, slug)
    assert body["active"]["name"] == "Terse"
    assert body["active"]["text"] == "Be terse."
    assert len(control_lines(slug)) == 1


def test_0056_hook_text_is_saved_with_the_variant(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "Hooked", "Base.")
    page.fill("[data-hook-event='before_reply']", "Check sources first.")
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    assert stored(hub, page, slug)["active"]["hooks"] == {"before_reply": "Check sources first."}


def test_0056_exactly_one_variant_is_active_after_make_active(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "First", "One.")
    add_variant(page, "Second", "Two.")
    page.click(MAKE_ACTIVE)
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    assert page.locator(ACTIVE_BADGE).count() == 1
    body = stored(hub, page, slug)
    assert [v["active"] for v in body["variants"]] == [False, True]
    assert body["active"]["name"] == "Second"


def test_0056_two_variants_are_compared_as_a_diff(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "First", "Be terse and cite sources.")
    add_variant(page, "Second", "Be verbose and cite sources.")

    page.wait_for_selector(f"{DIFF} .diff-view > del", timeout=WAIT_MS)
    assert "terse" in page.locator(f"{DIFF} .diff-view > del").first.inner_text()
    assert "verbose" in page.locator(f"{DIFF} .diff-view > ins").first.inner_text()


def test_0056_saved_variants_are_loaded_again_after_reload(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "Kept", "Persisted text.")
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    page.reload()
    page.click(TOGGLE)
    page.wait_for_selector(f"{VARIANT_BUTTON}:has-text('Kept')", timeout=WAIT_MS)
    assert page.input_value(TEXT) == "Persisted text."


def test_0056_deleting_the_active_variant_activates_another(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "First", "One.")
    add_variant(page, "Second", "Two.")
    page.click(f"{VARIANT_BUTTON}:has-text('First')")
    page.click(DELETE)
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    body = stored(hub, page, slug)
    assert [v["name"] for v in body["variants"]] == ["Second"]
    assert body["active"]["name"] == "Second"


def test_0056_a_hostile_variant_name_is_shown_as_text(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, HOSTILE_NAME, "text")
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('Saved')", timeout=WAIT_MS)

    assert page.locator(f"{PANEL} img").count() == 0
    assert page.evaluate("window.__pwned") is None
    assert HOSTILE_NAME in page.locator(VARIANT_BUTTON).first.inner_text()


def test_0056_empty_name_is_not_saved(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "", "text")
    page.click(SAVE)

    page.wait_for_selector(f"{STATUS}:has-text('Every variant needs a name')", timeout=WAIT_MS)
    assert stored(hub, page, slug)["variants"] == []


@pytest.mark.parametrize("language", ["en", "pl"])
def test_0056_labels_follow_the_language(hub, page, slug, language):
    open_panel(hub, page, slug, language)
    add_variant(page, "A", "x")
    page.click(SAVE)

    page.wait_for_selector(f"{STATUS}:has-text('{SAVED[language]}')", timeout=WAIT_MS)
    assert page.locator(TOGGLE).inner_text() == TOGGLE_LABEL[language]


@pytest.mark.parametrize("language", ["en", "pl"])
@pytest.mark.parametrize("device", ["phone", "desktop"])
def test_0056_screenshots(hub, page, slug, language, device):
    width, height = VIEWPORTS[device]
    page.set_viewport_size({"width": width, "height": height})
    open_panel(hub, page, slug, language)
    add_variant(page, "Terse", "Be terse and cite sources.")
    page.fill("[data-hook-event='on_stop']", "Summarise what changed.")
    add_variant(page, "Verbose", "Explain each step and cite sources.")
    page.click(SAVE)
    page.wait_for_selector(f"{STATUS}:has-text('{SAVED[language]}')", timeout=WAIT_MS)
    shot(page, f"agent-instructions-{language}-{width}.png")


@pytest.mark.parametrize("device", VIEWPORTS)
def test_0056_panel_does_not_overflow_horizontally(hub, page, slug, device):
    width, height = VIEWPORTS[device]
    page.set_viewport_size({"width": width, "height": height})
    open_panel(hub, page, slug)
    add_variant(page, "A very long variant name " * 4, "word " * 200)
    add_variant(page, "Other", "other " * 200)

    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


@pytest.mark.parametrize("device", ["phone", "tablet"])
def test_0056_controls_are_touch_targets_on_narrow_screens(hub, page, slug, device):
    width, height = VIEWPORTS[device]
    page.set_viewport_size({"width": width, "height": height})
    open_panel(hub, page, slug)
    add_variant(page, "A", "a")
    add_variant(page, "B", "b")

    for selector in (TOGGLE, NEW_VARIANT, SAVE, MAKE_ACTIVE, DELETE, VARIANT_BUTTON, "select[data-compare]", NAME, TEXT):
        box = page.locator(selector).first.bounding_box()
        assert box["height"] >= TOUCH_MIN_PX - SUBPIXEL_PX, selector
        assert box["width"] >= TOUCH_MIN_PX - SUBPIXEL_PX, selector


def test_0056_controls_show_a_focus_outline_and_have_contrast(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "A", "a")
    page.focus(SAVE)
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")

    assert page.locator(SAVE).evaluate("e => getComputedStyle(e).outlineStyle") == "solid"
    ratios = page.evaluate(
        """() => ['#instr-save', '#instr-new', '.instr-badge'].map(sel => {
            const e = document.querySelector(sel);
            const style = getComputedStyle(e);
            const lum = c => { const v = c.match(/\\d+/g).slice(0, 3).map(n => n / 255)
                .map(x => x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4));
                return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
            const a = lum(style.color), b = lum(style.backgroundColor);
            return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        })"""
    )
    page.evaluate("document.querySelector('#instr-save').scrollIntoView()")
    assert all(ratio >= 4.5 for ratio in ratios), ratios


def test_0056_fields_carry_the_size_limits_from_config(hub, page, slug):
    open_panel(hub, page, slug)
    limits = stored(hub, page, slug)["limits"]
    page.click(NEW_VARIANT)
    assert page.get_attribute(NAME, "maxlength") == str(limits["max_name_length"])
    assert page.get_attribute(TEXT, "maxlength") == str(limits["max_text_length"])
    hook = "[data-hook-event='on_stop']"
    assert page.get_attribute(hook, "maxlength") == str(limits["max_hook_text_length"])


def test_0056_new_variant_is_disabled_at_the_variant_limit(hub, page, slug):
    limits = stored(hub, page, slug)["limits"]
    variants = [{"name": f"v{i}", "text": "x", "active": i == 0} for i in range(limits["max_variants"])]
    page.request.put(f"{hub.url}/api/agent-instructions", data={"doc": slug, "variants": variants})
    open_panel(hub, page, slug)
    assert page.is_disabled(NEW_VARIANT)
    assert str(limits["max_variants"]) in page.inner_text("#instr-limit-hint")


def fill_variants_to_the_limit(hub, page, slug):
    limits = stored(hub, page, slug)["limits"]
    variants = [{"name": f"v{i}", "text": "x", "active": i == 0} for i in range(limits["max_variants"])]
    page.request.put(f"{hub.url}/api/agent-instructions", data={"doc": slug, "variants": variants})


CONTRAST_SCRIPT = """selector => {
    const element = document.querySelector(selector);
    const luminance = color => {
        const channels = color.match(/[\\d.]+/g).slice(0, 3).map(n => n / 255)
            .map(x => x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4));
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
    };
    const style = getComputedStyle(element);
    let backgroundElement = element;
    while (getComputedStyle(backgroundElement).backgroundColor === 'rgba(0, 0, 0, 0)') backgroundElement = backgroundElement.parentElement;
    const a = luminance(style.color), b = luminance(getComputedStyle(backgroundElement).backgroundColor);
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}"""


@pytest.mark.parametrize("language", ["en", "pl"])
def test_0056_limit_hint_is_a_status_region_and_describes_the_new_variant_button(hub, page, slug, language):
    fill_variants_to_the_limit(hub, page, slug)
    open_panel(hub, page, slug, language)

    assert page.get_attribute(LIMIT_HINT, "role") == "status"
    assert page.get_attribute(NEW_VARIANT, "aria-describedby") == "instr-limit-hint"
    assert page.is_disabled(NEW_VARIANT)


def test_0056_new_variant_button_has_no_description_below_the_variant_limit(hub, page, slug):
    open_panel(hub, page, slug)

    assert page.get_attribute(NEW_VARIANT, "aria-describedby") is None
    assert page.locator(LIMIT_HINT).count() == 0


@pytest.mark.parametrize("width", OVERFLOW_VIEWPORT_WIDTHS)
def test_0056_limit_hint_has_contrast_and_fits_the_screen(hub, page, slug, width):
    page.set_viewport_size({"width": width, "height": OVERFLOW_VIEWPORT_HEIGHT})
    fill_variants_to_the_limit(hub, page, slug)
    open_panel(hub, page, slug)

    box = page.locator(LIMIT_HINT).bounding_box()
    assert box["x"] + box["width"] <= width
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert page.evaluate(CONTRAST_SCRIPT, LIMIT_HINT) >= MIN_TEXT_CONTRAST


def test_0056_limit_hint_is_translated(hub, page, slug):
    limits = stored(hub, page, slug)["limits"]
    variants = [{"name": f"v{i}", "text": "x", "active": i == 0} for i in range(limits["max_variants"])]
    page.request.put(f"{hub.url}/api/agent-instructions", data={"doc": slug, "variants": variants})
    open_panel(hub, page, slug, "pl")
    assert "limit" in page.inner_text("#instr-limit-hint").lower()
    assert "Limit reached" not in page.inner_text("#instr-limit-hint")


def test_0056_fields_have_no_maxlength_when_the_hub_sends_no_limits(hub, page, slug):
    def without_limits(route):
        body = route.fetch().json()
        body.pop("limits", None)
        route.fulfill(json=body)

    page.route("**/api/agent-instructions?*", without_limits)
    open_panel(hub, page, slug)
    page.click(NEW_VARIANT)
    assert page.get_attribute(NAME, "maxlength") is None
    assert page.get_attribute(TEXT, "maxlength") is None
    assert page.is_enabled(NEW_VARIANT)


def test_0056_hostile_text_and_hook_are_shown_as_text_in_the_diff(hub, page, slug):
    open_panel(hub, page, slug)
    add_variant(page, "a", "plain")
    add_variant(page, "b", HOSTILE_NAME)
    page.fill("[data-hook-event='on_stop']", HOSTILE_NAME)
    page.wait_for_selector(f"{DIFF} .diff-view", timeout=WAIT_MS)
    assert page.evaluate("window.__pwned") is None
    assert page.locator(f"{DIFF} img").count() == 0
