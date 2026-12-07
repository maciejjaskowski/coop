"""ADR 0056: the armed hand-over stop button is red and announced in a live region, in a real browser."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

SHOTS_DIR = os.environ.get("ARMED_STOP_SHOTS_DIR")
AGENT_ID = "agent-old"
POLL_TIMEOUT_MS = 8000
HAND_OVER_BUTTON = "[data-hand-over-start]"
STOP_BUTTON = "[data-hand-over-stop]"
ARMED_STATUS = "#hand-over-armed-status"
LANGUAGE_KEY = "interactive-doc-lang"
VIEWPORTS = {"375": {"width": 375, "height": 800}, "768": {"width": 768, "height": 900}, "1440": {"width": 1440, "height": 900}}
PHONE_TOUCH_TARGET_PX = 44
RED = "rgb(185, 28, 28)"
LANGUAGE_BUTTON = 'button[data-language="{}"]'
WAIT_FOR_POLLS_MS = 6000
MIN_TEXT_CONTRAST = 4.5
ARMED_PHRASE = {"en": "Click again to confirm", "pl": "Kliknij ponownie, aby potwierdzić"}
CONTRAST_JS = """el => {
  const lin = c => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  const lum = rgb => 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
  const parse = value => value.match(/\\d+/g).slice(0, 3).map(Number);
  let backdrop = el;
  while (backdrop && /rgba\\(.*, 0\\)$|^transparent$/.test(getComputedStyle(backdrop).backgroundColor)) backdrop = backdrop.parentElement;
  if (!backdrop) throw new Error("no opaque background found");
  const fg = lum(parse(getComputedStyle(el).color));
  const bg = lum(parse(getComputedStyle(backdrop).backgroundColor));
  return (Math.max(fg, bg) + 0.05) / (Math.min(fg, bg) + 0.05);
}"""


def shot(page, name):
    if SHOTS_DIR:
        Path(SHOTS_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS_DIR) / name))


def pending_page(browser, hub, language, width):
    page = browser.new_page(viewport=VIEWPORTS[width])
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Armed stop"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": AGENT_ID})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.evaluate(f"localStorage.setItem('{LANGUAGE_KEY}', '{language}')")
    page.reload()
    page.wait_for_selector(HAND_OVER_BUTTON, timeout=POLL_TIMEOUT_MS)
    page.click(HAND_OVER_BUTTON)
    page.wait_for_selector(STOP_BUTTON, timeout=POLL_TIMEOUT_MS)
    return page


def armed_page(browser, hub, language="en", width="1440"):
    page = pending_page(browser, hub, language, width)
    page.click(STOP_BUTTON)
    page.wait_for_selector(f"{STOP_BUTTON}[data-armed]", timeout=POLL_TIMEOUT_MS)
    return page


def status_text(page):
    return page.locator(ARMED_STATUS).inner_text()


def wait_until_disarmed(page):
    page.wait_for_selector(f"{STOP_BUTTON}[data-armed]", state="detached", timeout=POLL_TIMEOUT_MS)


def test_adr_0056_unarmed_stop_is_plain_and_the_region_is_empty(browser, hub):
    page = pending_page(browser, hub, "en", "1440")
    assert page.locator(STOP_BUTTON).get_attribute("data-armed") is None
    assert status_text(page) == ""
    shot(page, "normal-en-1440.png")


def test_adr_0056_armed_stop_has_red_text_and_border(browser, hub):
    stop = armed_page(browser, hub).locator(STOP_BUTTON)
    assert stop.get_attribute("data-armed") == "true"
    assert stop.evaluate("el => getComputedStyle(el).color") == RED
    assert stop.evaluate("el => getComputedStyle(el).borderTopColor") == RED


def test_adr_0056_armed_stop_text_contrast_is_enough(browser, hub):
    stop = armed_page(browser, hub).locator(STOP_BUTTON)
    assert stop.evaluate(CONTRAST_JS) >= MIN_TEXT_CONTRAST


@pytest.mark.parametrize("language", ["en", "pl"])
def test_adr_0056_armed_text_is_in_the_live_region(browser, hub, language):
    page = armed_page(browser, hub, language)
    status = page.locator(ARMED_STATUS)
    assert status.get_attribute("role") == "status"
    assert ARMED_PHRASE[language] in status.inner_text()
    assert ARMED_PHRASE[language] in page.locator(STOP_BUTTON).inner_text()


def test_adr_0056_focus_stays_on_the_armed_stop(browser, hub):
    stop = armed_page(browser, hub).locator(STOP_BUTTON)
    assert stop.evaluate("el => el === document.activeElement")


@pytest.mark.parametrize("language", ["en", "pl"])
@pytest.mark.parametrize("width", sorted(VIEWPORTS))
def test_adr_0056_armed_stop_does_not_overflow(browser, hub, language, width):
    page = pending_page(browser, hub, language, width)
    shot(page, f"normal-{language}-{width}.png")
    page.click(STOP_BUTTON)
    page.wait_for_selector(f"{STOP_BUTTON}[data-armed]", timeout=POLL_TIMEOUT_MS)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    shot(page, f"armed-{language}-{width}.png")


@pytest.mark.parametrize("language", ["en", "pl"])
@pytest.mark.parametrize("width", ["375", "768"])
def test_adr_0056_armed_stop_is_a_phone_touch_target(browser, hub, language, width):
    stop = armed_page(browser, hub, language, width).locator(STOP_BUTTON)
    assert stop.bounding_box()["height"] >= PHONE_TOUCH_TARGET_PX


def test_adr_0056_disarming_clears_the_style_and_the_announcement(browser, hub):
    page = armed_page(browser, hub)
    wait_until_disarmed(page)
    assert status_text(page) == ""
    assert "click again" not in page.locator(STOP_BUTTON).inner_text().lower()


def test_adr_0056_second_click_stop_clears_the_announcement(browser, hub):
    page = armed_page(browser, hub)
    assert status_text(page) != ""
    page.click(STOP_BUTTON)
    page.wait_for_function("document.getElementById('hand-over-armed-status').textContent === ''", timeout=POLL_TIMEOUT_MS)
    page.wait_for_selector(STOP_BUTTON, state="detached", timeout=POLL_TIMEOUT_MS)
    assert page.locator(STOP_BUTTON).count() == 0


def test_adr_0056_polls_do_not_rewrite_the_live_region_while_armed(browser, hub):
    page = armed_page(browser, hub)
    page.evaluate(
        """() => {
          window.armedStatusWrites = 0;
          new MutationObserver(records => { window.armedStatusWrites += records.length; })
            .observe(document.getElementById('hand-over-armed-status'), { childList: true, characterData: true, subtree: true });
        }"""
    )
    page.evaluate("() => { renderHandOver(lastState); renderHandOver(lastState); }")
    page.wait_for_timeout(WAIT_FOR_POLLS_MS // 2)
    assert page.locator(f"{STOP_BUTTON}[data-armed]").count() == 1
    assert page.evaluate("window.armedStatusWrites") == 0


def test_adr_0056_language_switch_while_armed_announces_in_the_new_language(browser, hub):
    page = armed_page(browser, hub, "en")
    assert ARMED_PHRASE["en"] in status_text(page)
    page.click(LANGUAGE_BUTTON.format("pl"))
    assert page.locator(f"{STOP_BUTTON}[data-armed]").count() == 1
    assert ARMED_PHRASE["pl"] in status_text(page)
    assert ARMED_PHRASE["pl"] in page.locator(STOP_BUTTON).inner_text()
    assert ARMED_PHRASE["en"] not in status_text(page)


def test_adr_0056_click_elsewhere_disarms(browser, hub):
    page = armed_page(browser, hub)
    page.mouse.click(2, 2)
    assert page.locator(f"{STOP_BUTTON}[data-armed]").count() == 0
    assert status_text(page) == ""


def test_adr_0056_escape_disarms_and_keeps_focus(browser, hub):
    page = armed_page(browser, hub)
    page.keyboard.press("Escape")
    assert page.locator(f"{STOP_BUTTON}[data-armed]").count() == 0
    assert status_text(page) == ""
    assert page.evaluate("document.activeElement.hasAttribute('data-hand-over-stop')")


def test_adr_0056_tab_away_disarms(browser, hub):
    page = armed_page(browser, hub)
    page.keyboard.press("Tab")
    assert page.evaluate("!document.activeElement.hasAttribute('data-armed')")
    assert page.locator(f"{STOP_BUTTON}[data-armed]").count() == 0
    assert status_text(page) == ""


def test_adr_0056_timeout_disarm_keeps_keyboard_focus_on_the_button(browser, hub):
    page = armed_page(browser, hub)
    wait_until_disarmed(page)
    assert page.evaluate("document.activeElement.hasAttribute('data-hand-over-stop')")
