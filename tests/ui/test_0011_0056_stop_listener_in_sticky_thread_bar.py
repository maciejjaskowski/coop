"""ADR 0011, 0056: the owner stops Listeners from the sticky thread bar at any scroll position."""

import json

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

WAIT_MS = 15000
AGENT_ONE = "agent-one"
AGENT_TWO = "agent-two"
BAR_STOP = "#thread-bar-stop-listeners"
THREAD_BAR = "#thread-bar"
HEADER_STOP = "button.stop-listener"
TOUCH_MIN_TARGET_PX = 44
SLOW_CLEAR_MS = 1500
FOCUS_RING_COLOR = "rgb(79, 70, 229)"
FOCUS_RING_MIN_WIDTH_PX = 2
THREAD_BAR_MAX_HEIGHT_PX = 56
VIEWPORTS = {"phone": (375, 800), "tablet": (768, 900), "desktop": (1440, 900)}
TALL_FILLER_PX = 6000
SCROLL_PAST_HEADER = f"""
const filler = document.createElement('div');
filler.style.height = '{TALL_FILLER_PX}px';
document.body.appendChild(filler);
window.scrollTo(0, {TALL_FILLER_PX} / 2);
"""
ONE_AGENT_LABEL_EN = f"Stop agent {AGENT_ONE}"
ALL_AGENTS_LABEL_EN = "Stop all 2 agents"
ALL_AGENTS_LABEL_PL = "Zatrzymaj wszystkich agentów (2)"


@pytest.fixture
def slug(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Bar"}).json()["slug"]
    for agent_id in (AGENT_ONE, AGENT_TWO):
        page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": agent_id})
    return created


def open_doc(hub, page, slug, size_name="desktop"):
    width, height = VIEWPORTS[size_name]
    page.set_viewport_size({"width": width, "height": height})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(".doc-listener", timeout=WAIT_MS)


def stop_lines(slug):
    lines = (storage.DATA_DIR / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if json.loads(line)["type"] == "stop_listening"]


@pytest.mark.parametrize("size_name", VIEWPORTS)
def test_stop_control_stays_visible_in_the_thread_bar_after_scrolling_past_the_header(hub, page, slug, size_name):
    open_doc(hub, page, slug, size_name)
    page.evaluate(SCROLL_PAST_HEADER)
    header_stop = page.locator(HEADER_STOP).first.bounding_box()
    assert header_stop["y"] + header_stop["height"] < 0
    box = page.locator(BAR_STOP).bounding_box()
    bar = page.locator(THREAD_BAR).bounding_box()
    assert bar["y"] == 0
    assert box["y"] >= 0 and box["y"] + box["height"] <= bar["height"]
    assert box["x"] + box["width"] <= page.viewport_size["width"]


def test_bar_stop_after_scrolling_stops_every_listener(hub, page, slug):
    open_doc(hub, page, slug)
    page.evaluate(SCROLL_PAST_HEADER)
    page.click(BAR_STOP)
    page.wait_for_selector("#doc-listeners .no-listeners", state="attached", timeout=WAIT_MS)
    assert sorted(line["agent_id"] for line in stop_lines(slug)) == [AGENT_ONE, AGENT_TWO]
    assert not page.locator(BAR_STOP).is_visible()


def test_bar_stop_is_hidden_while_no_agent_listens(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Empty"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.wait_for_selector("#doc-listeners .no-listeners", state="attached", timeout=WAIT_MS)
    assert not page.locator(BAR_STOP).is_visible()


def test_bar_stop_shows_the_listener_count_and_names_the_agent_when_one_listens(hub, page, slug):
    open_doc(hub, page, slug)
    assert page.locator(BAR_STOP).inner_text().endswith("2")
    assert page.locator(BAR_STOP).get_attribute("aria-label") == ALL_AGENTS_LABEL_EN
    page.click(f"{HEADER_STOP}[data-agent='{AGENT_TWO}']")
    page.wait_for_function(f"document.querySelector('{BAR_STOP}').getAttribute('aria-label') === '{ONE_AGENT_LABEL_EN}'", timeout=WAIT_MS)
    assert page.locator(BAR_STOP).inner_text().endswith("1")


def test_bar_stop_label_follows_the_language(hub, browser, slug):
    page = browser.new_context(locale="pl").new_page()
    open_doc(hub, page, slug)
    assert page.locator(BAR_STOP).get_attribute("aria-label") == ALL_AGENTS_LABEL_PL


@pytest.mark.parametrize("size_name", VIEWPORTS)
def test_bar_stop_fits_without_overflow_and_meets_the_touch_target(hub, page, slug, size_name):
    open_doc(hub, page, slug, size_name)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert page.locator(THREAD_BAR).bounding_box()["height"] <= THREAD_BAR_MAX_HEIGHT_PX
    box = page.locator(BAR_STOP).bounding_box()
    if page.viewport_size["width"] <= 768:
        assert box["height"] >= TOUCH_MIN_TARGET_PX and box["width"] >= TOUCH_MIN_TARGET_PX
    assert page.evaluate("document.querySelector('#thread-bar-title').getBoundingClientRect().width > 0")


def test_bar_stop_has_a_visible_focus_ring(hub, page, slug):
    open_doc(hub, page, slug)
    page.focus(BAR_STOP)
    ring = page.evaluate(f"(() => {{ const s = getComputedStyle(document.querySelector('{BAR_STOP}')); return [s.outlineStyle, s.outlineColor, parseFloat(s.outlineWidth)]; }})()")
    assert ring[0] != "none" and ring[1] == FOCUS_RING_COLOR and ring[2] >= FOCUS_RING_MIN_WIDTH_PX


def test_focus_leaves_the_bar_stop_to_the_search_field_after_the_last_stop(hub, page, slug):
    open_doc(hub, page, slug)
    page.focus(BAR_STOP)
    page.keyboard.press("Enter")
    page.wait_for_selector("#doc-listeners .no-listeners", state="attached", timeout=WAIT_MS)
    assert page.evaluate("document.activeElement.id") == "thread-search-input"


def test_bar_stop_is_disabled_until_the_calls_end(hub, page, slug):
    open_doc(hub, page, slug)

    def delay_then_continue(route):
        page.wait_for_timeout(SLOW_CLEAR_MS)
        route.continue_()

    page.route("**/api/listeners/clear", delay_then_continue)
    page.click(BAR_STOP, no_wait_after=True)
    assert page.locator(BAR_STOP).is_disabled()
    page.wait_for_selector("#doc-listeners .no-listeners", state="attached", timeout=WAIT_MS)
