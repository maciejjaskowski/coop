"""ADR 0011, 0056: the owner stops a Listener from the thread page, in a real browser."""

import json
from datetime import datetime, timedelta, timezone

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

WAIT_MS = 15000
AGENT_ONE = "agent-one"
AGENT_TWO = "agent-two"
HOSTILE_AGENT = "<img src=x onerror=window.__pwned=1>"
LISTENER = ".doc-listener"
STOP_BUTTON = "button.stop-listener"
NO_AGENT = "#doc-listeners .no-listeners"
SILENCE_TIMEOUT_SECONDS = 120
SILENT_FOR_SECONDS = 7 * 60
TOUCH_MIN_TARGET_PX = 44
VIEWPORTS = {"phone": (375, 800), "tablet": (768, 900), "desktop": (1440, 900)}
NO_AGENT_EN = "no agent watches this thread"
NO_AGENT_PL = "żaden agent nie śledzi tego wątku"
STOP_LABEL_PL = "Zatrzymaj agenta"
STOP_LABEL_EN = "Stop agent"
SLOW_CLEAR_SECONDS = 1.5
START = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
POLL_INTERVAL_MS = 2500
POLLS_TO_WAIT = 2
POLL_WAIT_MS = POLL_INTERVAL_MS * POLLS_TO_WAIT + 1000
FOCUS_LOOP_RUNS = 5
FOCUS_SETTLE_MS = 300
SLOW_FAILURE_MS = 200
ACTIVE_AGENT_JS = "document.activeElement.dataset.agent || document.activeElement.tagName"
HEADER_HEIGHT_JS = "document.getElementById('doc-listeners').getBoundingClientRect().height"
SAVE_ERROR = "#resolve-save-error"
STOP_FAILED_EN = "Agent agent-one was not stopped"
STOP_FAILED_PL = "Nie udało się zatrzymać agenta agent-one"
MORE_HINT = "#doc-listeners-more"
MANY_LISTENERS = 60
MORE_HINT_EN = f"Agents: {MANY_LISTENERS}. Scroll the list to see all."
MORE_HINT_PL = f"Agentów: {MANY_LISTENERS}. Przewiń listę, aby zobaczyć wszystkich."
HINT_VIEWPORTS = {"phone": (375, 800), "desktop": (1440, 900)}
STATE_ROUTE = "**/api/state?*"
SETTLE_AFTER_STALE_MS = 700
HAND_OVER_STOP = "[data-hand-over-stop]"
CLEAR_ROUTE = "**/api/listeners/clear"
COMPACT_TOUCH_TARGET_PX = 24
STOP_CONTROL_VIEWPORTS = {375: TOUCH_MIN_TARGET_PX, 1440: COMPACT_TOUCH_TARGET_PX}
HELD_WAIT_MS = 5000
HELD_POLL_MS = 50
HINT_ALL_VISIBLE_CASES = {"phone_3": (375, 3), "phone_4": (375, 4), "tablet_6": (768, 6)}


def stop_button(agent_id):
    return f"{STOP_BUTTON}[data-agent='{agent_id}']"


@pytest.fixture
def slug(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Stop"}).json()["slug"]
    for agent_id in (AGENT_ONE, AGENT_TWO):
        page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": agent_id})
    return created


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(LISTENER, timeout=WAIT_MS)


def control_lines(slug):
    lines = (storage.DATA_DIR / slug / "comments.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_thread_page_lists_listeners_each_with_a_stop_button(hub, page, slug):
    open_doc(hub, page, slug)
    assert page.locator(LISTENER).count() == 2
    assert page.locator(stop_button(AGENT_ONE)).count() == 1
    assert page.locator(stop_button(AGENT_TWO)).count() == 1


def test_stop_removes_the_listener_and_appends_stop_listening(hub, page, slug):
    open_doc(hub, page, slug)
    page.click(stop_button(AGENT_ONE))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    assert page.locator(f"{LISTENER}[data-agent={AGENT_TWO}]").count() == 1
    lines = control_lines(slug)
    assert [(line["type"], line["agent_id"]) for line in lines] == [("stop_listening", AGENT_ONE)]


def test_after_the_last_stop_the_page_says_no_agent_watches(hub, page, slug):
    open_doc(hub, page, slug)
    for agent_id in (AGENT_ONE, AGENT_TWO):
        page.click(stop_button(agent_id))
        page.wait_for_selector(f"{LISTENER}[data-agent={agent_id}]", state="detached", timeout=WAIT_MS)
    page.wait_for_selector(NO_AGENT, timeout=WAIT_MS)
    assert page.locator(NO_AGENT).inner_text() == NO_AGENT_EN
    assert page.locator(STOP_BUTTON).count() == 0


def test_page_with_no_listener_says_no_agent_watches(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Empty"}).json()["slug"]
    page.goto(f"{hub.url}/{created}/doc.html")
    page.wait_for_selector(NO_AGENT, timeout=WAIT_MS)


def test_stop_button_is_disabled_until_the_call_ends(hub, page, slug):
    open_doc(hub, page, slug)

    def delay_then_continue(route):
        page.wait_for_timeout(SLOW_CLEAR_SECONDS * 1000)
        route.continue_()

    page.route("**/api/listeners/clear", delay_then_continue)
    page.click(stop_button(AGENT_ONE), no_wait_after=True)
    assert page.locator(stop_button(AGENT_ONE)).is_disabled()
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    assert len([line for line in control_lines(slug) if line["agent_id"] == AGENT_ONE]) == 1


def test_silent_agent_keeps_its_mark_beside_the_stop_button(hub, page, slug, monkeypatch):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)
    monkeypatch.setattr(storage, "utc_now", lambda: datetime.now(timezone.utc) + timedelta(seconds=SILENT_FOR_SECONDS))
    open_doc(hub, page, slug)
    silent = page.locator(f"{LISTENER}[data-silent=true][data-agent={AGENT_ONE}]")
    silent.wait_for(timeout=WAIT_MS)
    assert silent.inner_text().startswith(f"{AGENT_ONE} - silent for ")
    assert page.locator(stop_button(AGENT_ONE)).count() == 1


def test_hostile_agent_id_is_shown_as_text(hub, page, slug):
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": HOSTILE_AGENT})
    open_doc(hub, page, slug)
    page.wait_for_function("document.querySelectorAll('.doc-listener').length === 3", timeout=WAIT_MS)
    assert page.evaluate("window.__pwned") is None
    assert page.locator(f"{LISTENER} img").count() == 0


@pytest.mark.parametrize("size_name", VIEWPORTS)
def test_no_horizontal_overflow_and_touch_target_on_phone(hub, page, slug, size_name):
    width, height = VIEWPORTS[size_name]
    page.set_viewport_size({"width": width, "height": height})
    open_doc(hub, page, slug)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    box = page.locator(stop_button(AGENT_ONE)).bounding_box()
    if width <= 768:
        assert box["height"] >= TOUCH_MIN_TARGET_PX and box["width"] >= TOUCH_MIN_TARGET_PX


def test_stop_button_has_a_visible_focus_ring(hub, page, slug):
    open_doc(hub, page, slug)
    page.focus(stop_button(AGENT_ONE))
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
    assert outline != "none"


def test_polish_labels(hub, browser, slug):
    page = browser.new_context(locale="pl").new_page()
    open_doc(hub, page, slug)
    assert page.locator(stop_button(AGENT_ONE)).get_attribute("aria-label").startswith(STOP_LABEL_PL)
    for agent_id in (AGENT_ONE, AGENT_TWO):
        page.click(stop_button(agent_id))
        page.wait_for_selector(f"{LISTENER}[data-agent={agent_id}]", state="detached", timeout=WAIT_MS)
    page.wait_for_selector(NO_AGENT, timeout=WAIT_MS)
    assert page.locator(NO_AGENT).inner_text() == NO_AGENT_PL


def test_english_stop_label(hub, page, slug):
    open_doc(hub, page, slug)
    assert page.locator(stop_button(AGENT_ONE)).get_attribute("aria-label").startswith(STOP_LABEL_EN)


def slow_failure(page):
    def respond(route):
        page.wait_for_timeout(SLOW_FAILURE_MS)
        route.fulfill(status=500, body="{}")

    return respond


def test_keyboard_focus_survives_a_poll(hub, page, slug):
    open_doc(hub, page, slug)
    page.focus(stop_button(AGENT_TWO))
    page.wait_for_timeout(POLL_WAIT_MS)
    assert page.evaluate("document.activeElement.dataset.agent") == AGENT_TWO
    assert page.evaluate("document.activeElement.classList.contains('stop-listener')")


def test_focus_survives_a_new_listener_joining(hub, page, slug):
    open_doc(hub, page, slug)
    page.focus(stop_button(AGENT_ONE))
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": "agent-three"})
    page.wait_for_selector(f"{LISTENER}[data-agent=agent-three]", timeout=WAIT_MS)
    assert page.evaluate("document.activeElement.dataset.agent") == AGENT_ONE


def test_failed_clear_keeps_the_listener_and_does_not_throw(hub, page, slug):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    open_doc(hub, page, slug)
    page.route("**/api/listeners/clear", lambda route: route.fulfill(status=500, body="{}"))
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        f"!document.querySelector(\"{STOP_BUTTON}[data-agent='{AGENT_ONE}']\").disabled", timeout=WAIT_MS
    )
    assert page.locator(f"{LISTENER}[data-agent={AGENT_ONE}]").count() == 1
    page.unroute("**/api/listeners/clear")
    page.route("**/api/listeners/clear", lambda route: route.abort())
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        f"!document.querySelector(\"{STOP_BUTTON}[data-agent='{AGENT_ONE}']\").disabled", timeout=WAIT_MS
    )
    assert page.locator(f"{LISTENER}[data-agent={AGENT_ONE}]").count() == 1
    assert errors == []


def test_listener_line_height_is_stable_between_none_one_and_many(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Height"}).json()["slug"]
    page.set_viewport_size({"width": 375, "height": 800})
    page.goto(f"{hub.url}/{created}/doc.html")
    page.wait_for_selector(NO_AGENT, timeout=WAIT_MS)
    none_height = page.evaluate(HEADER_HEIGHT_JS)
    page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": AGENT_ONE})
    page.wait_for_selector(LISTENER, timeout=WAIT_MS)
    assert page.evaluate(HEADER_HEIGHT_JS) == none_height
    for index in range(8):
        page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": f"{'long-' * 15}{index}"})
    page.wait_for_function("document.querySelectorAll('.doc-listener').length === 9", timeout=WAIT_MS)
    assert page.evaluate(HEADER_HEIGHT_JS) <= 2 * none_height


def test_focus_moves_to_another_stop_button_after_each_stop_with_others_remaining(hub, page):
    for run in range(FOCUS_LOOP_RUNS):
        created = page.request.post(f"{hub.url}/api/docs", data={"title": f"Focus {run}"}).json()["slug"]
        for agent_id in (AGENT_ONE, AGENT_TWO):
            page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": agent_id})
        open_doc(hub, page, created)
        page.focus(stop_button(AGENT_ONE))
        page.keyboard.press("Space")
        page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
        page.wait_for_timeout(FOCUS_SETTLE_MS)
        assert page.evaluate(ACTIVE_AGENT_JS) == AGENT_TWO, f"run {run}"
        assert page.evaluate("document.activeElement.classList.contains('stop-listener')")


def test_focus_returns_to_the_same_button_after_each_failed_stop(hub, page, slug):
    open_doc(hub, page, slug)
    page.route("**/api/listeners/clear", slow_failure(page))
    for run in range(FOCUS_LOOP_RUNS):
        page.focus(stop_button(AGENT_ONE))
        page.keyboard.press("Space")
        page.wait_for_function(
            f"!document.querySelector(\"{STOP_BUTTON}[data-agent='{AGENT_ONE}']\").disabled", timeout=WAIT_MS
        )
        page.wait_for_timeout(FOCUS_SETTLE_MS)
        assert page.evaluate(ACTIVE_AGENT_JS) == AGENT_ONE, f"run {run}"
        assert page.evaluate("document.activeElement.classList.contains('stop-listener')")


def test_stop_result_is_announced_in_a_status_region(hub, page, slug):
    open_doc(hub, page, slug)
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        "document.getElementById('listener-status').textContent === 'Agent agent-one stopped'", timeout=WAIT_MS
    )
    page.route("**/api/listeners/clear", lambda route: route.fulfill(status=500, body="{}"))
    page.click(stop_button(AGENT_TWO))
    page.wait_for_function(
        "document.getElementById('listener-status').textContent === 'Agent agent-two was not stopped'",
        timeout=WAIT_MS,
    )


def test_stop_result_is_announced_in_polish(hub, browser, slug):
    page = browser.new_context(locale="pl").new_page()
    open_doc(hub, page, slug)
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        "document.getElementById('listener-status').textContent === 'Agent agent-one zatrzymany'", timeout=WAIT_MS
    )
    page.route("**/api/listeners/clear", lambda route: route.fulfill(status=500, body="{}"))
    page.click(stop_button(AGENT_TWO))
    page.wait_for_function(
        "document.getElementById('listener-status').textContent === 'Nie udało się zatrzymać agenta agent-two'",
        timeout=WAIT_MS,
    )


@pytest.mark.parametrize("failure", ["server_error", "network_error"])
def test_adr_0056_failed_stop_shows_a_visible_message(hub, page, slug, failure):
    open_doc(hub, page, slug)
    if failure == "server_error":
        page.route("**/api/listeners/clear", lambda route: route.fulfill(status=500, body="{}"))
    else:
        page.route("**/api/listeners/clear", lambda route: route.abort())
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        f"document.querySelector('{SAVE_ERROR}').textContent.includes('{STOP_FAILED_EN}')", timeout=WAIT_MS
    )
    assert page.locator(SAVE_ERROR).is_visible()


def test_adr_0056_failed_stop_message_is_shown_in_polish(hub, browser, slug):
    page = browser.new_context(locale="pl").new_page()
    open_doc(hub, page, slug)
    page.route("**/api/listeners/clear", lambda route: route.fulfill(status=500, body="{}"))
    page.click(stop_button(AGENT_ONE))
    page.wait_for_function(
        f"document.querySelector('{SAVE_ERROR}').textContent.includes('{STOP_FAILED_PL}')", timeout=WAIT_MS
    )


def test_adr_0056_successful_stop_shows_no_error_message(hub, page, slug):
    open_doc(hub, page, slug)
    page.click(stop_button(AGENT_ONE))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    assert page.locator(SAVE_ERROR).inner_text() == ""


def seed_many_listeners(hub, page, count):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Many"}).json()["slug"]
    for index in range(count):
        page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": f"agent-{index:02d}"})
    return created


@pytest.mark.parametrize("size_name", HINT_VIEWPORTS)
def test_adr_0056_capped_stop_list_shows_a_count_hint(hub, page, size_name):
    width, height = HINT_VIEWPORTS[size_name]
    page.set_viewport_size({"width": width, "height": height})
    created = seed_many_listeners(hub, page, MANY_LISTENERS)
    open_doc(hub, page, created)
    page.wait_for_function(f"document.querySelectorAll('.doc-listener').length === {MANY_LISTENERS}", timeout=WAIT_MS)
    page.wait_for_function(f"document.querySelector('{MORE_HINT}').textContent === '{MORE_HINT_EN}'", timeout=WAIT_MS)
    assert page.locator(MORE_HINT).is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


@pytest.mark.parametrize("case_name", HINT_ALL_VISIBLE_CASES)
def test_adr_0056_hint_stays_hidden_when_every_agent_is_visible_in_the_capped_list(hub, page, case_name):
    width, count = HINT_ALL_VISIBLE_CASES[case_name]
    page.set_viewport_size({"width": width, "height": 900})
    created = seed_many_listeners(hub, page, count)
    open_doc(hub, page, created)
    page.wait_for_function(f"document.querySelectorAll('.doc-listener').length === {count}", timeout=WAIT_MS)
    assert page.locator(MORE_HINT).is_hidden()


def test_adr_0056_uncapped_stop_list_shows_no_hint(hub, page, slug):
    open_doc(hub, page, slug)
    assert page.locator(MORE_HINT).is_hidden()


def test_adr_0056_count_hint_is_shown_in_polish(hub, browser):
    page = browser.new_context(locale="pl", viewport={"width": 375, "height": 800}).new_page()
    created = seed_many_listeners(hub, page, MANY_LISTENERS)
    open_doc(hub, page, created)
    page.wait_for_function(f"document.querySelector('{MORE_HINT}').textContent === '{MORE_HINT_PL}'", timeout=WAIT_MS)


def test_adr_0056_count_hint_goes_away_when_listeners_are_stopped_down_to_one(hub, page):
    page.set_viewport_size({"width": 375, "height": 800})
    created = seed_many_listeners(hub, page, MANY_LISTENERS)
    open_doc(hub, page, created)
    page.wait_for_function(f"!document.querySelector('{MORE_HINT}').classList.contains('hidden')", timeout=WAIT_MS)
    for index in range(MANY_LISTENERS - 1):
        page.request.post(f"{hub.url}/api/listeners/clear", data={"doc": created, "agent_id": f"agent-{index:02d}"})
    page.wait_for_function(f"document.querySelector('{MORE_HINT}').classList.contains('hidden')", timeout=WAIT_MS)


class HeldStateResponse:
    def __init__(self, page, hold_count=1):
        self.held = []
        self.hold_count = hold_count
        self.page = page
        page.route(STATE_ROUTE, self.hold_first)

    def hold_first(self, route):
        if len(self.held) >= self.hold_count:
            route.continue_()
            return
        self.held.append((route, route.fetch()))

    def wait_until_held(self, count=1):
        waited_ms = 0
        while len(self.held) < count:
            assert waited_ms < HELD_WAIT_MS, "state response was never held"
            self.page.wait_for_timeout(HELD_POLL_MS)
            waited_ms += HELD_POLL_MS

    def release(self, index=0):
        route, response = self.held[index]
        route.fulfill(response=response)


def test_adr_0056_stopped_listener_stays_hidden_when_an_older_state_response_arrives(hub, page, slug):
    open_doc(hub, page, slug)
    stale = HeldStateResponse(page)
    stale.wait_until_held()
    page.click(stop_button(AGENT_ONE))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    stale.release()
    page.wait_for_timeout(SETTLE_AFTER_STALE_MS)
    assert page.locator(f"{LISTENER}[data-agent={AGENT_ONE}]").count() == 0
    assert page.locator(stop_button(AGENT_ONE)).count() == 0
    assert page.locator(f"{LISTENER}[data-agent={AGENT_TWO}]").count() == 1
    assert [line["agent_id"] for line in control_lines(slug)] == [AGENT_ONE]


def test_adr_0056_listener_that_registers_again_after_a_stop_shows_at_the_next_poll(hub, page, slug):
    open_doc(hub, page, slug)
    page.click(stop_button(AGENT_ONE))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    page.request.post(f"{hub.url}/api/listen", data={"doc": slug, "agent_id": AGENT_ONE})
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", timeout=POLL_WAIT_MS)


def hand_over_stop(agent_id):
    return f"{HAND_OVER_STOP}[data-agent='{agent_id}']"


def test_adr_0056_hand_over_stopped_agent_stays_hidden_when_an_older_state_response_arrives(hub, page, slug, monkeypatch):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)
    monkeypatch.setattr(storage, "utc_now", lambda: datetime.now(timezone.utc) + timedelta(seconds=SILENT_FOR_SECONDS))
    open_doc(hub, page, slug)
    page.wait_for_selector(hand_over_stop(AGENT_ONE), timeout=WAIT_MS)
    stale = HeldStateResponse(page)
    stale.wait_until_held()
    page.click(hand_over_stop(AGENT_ONE))
    page.wait_for_selector(hand_over_stop(AGENT_ONE), state="detached", timeout=WAIT_MS)
    stale.release()
    page.wait_for_timeout(SETTLE_AFTER_STALE_MS)
    assert page.locator(hand_over_stop(AGENT_ONE)).count() == 0
    assert page.locator(f"{LISTENER}[data-agent={AGENT_ONE}]").count() == 0
    assert [line["agent_id"] for line in control_lines(slug)] == [AGENT_ONE]


def test_adr_0056_hand_over_stop_hides_the_agent_when_an_older_response_arrives_before_the_newer_one(
    hub, page, slug, monkeypatch
):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)
    monkeypatch.setattr(storage, "utc_now", lambda: datetime.now(timezone.utc) + timedelta(seconds=SILENT_FOR_SECONDS))
    open_doc(hub, page, slug)
    page.wait_for_selector(hand_over_stop(AGENT_ONE), timeout=WAIT_MS)
    stale = HeldStateResponse(page, hold_count=2)
    stale.wait_until_held()
    page.click(hand_over_stop(AGENT_ONE))
    stale.wait_until_held(count=2)
    stale.release(0)
    page.wait_for_timeout(SETTLE_AFTER_STALE_MS)
    assert page.locator(hand_over_stop(AGENT_ONE)).count() == 0
    stale.release(1)
    page.wait_for_timeout(SETTLE_AFTER_STALE_MS)
    assert page.locator(hand_over_stop(AGENT_ONE)).count() == 0


@pytest.mark.parametrize("failure", ["server_error", "network_error"])
@pytest.mark.parametrize("size_name", VIEWPORTS)
def test_adr_0056_failed_hand_over_stop_keeps_the_agent_and_shows_a_visible_message(
    hub, page, slug, monkeypatch, size_name, failure
):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)
    monkeypatch.setattr(storage, "utc_now", lambda: datetime.now(timezone.utc) + timedelta(seconds=SILENT_FOR_SECONDS))
    width, height = VIEWPORTS[size_name]
    page.set_viewport_size({"width": width, "height": height})
    open_doc(hub, page, slug)
    page.wait_for_selector(hand_over_stop(AGENT_ONE), timeout=WAIT_MS)
    if failure == "server_error":
        page.route(CLEAR_ROUTE, lambda route: route.fulfill(status=500, body="{}"))
    else:
        page.route(CLEAR_ROUTE, lambda route: route.abort())
    page.click(hand_over_stop(AGENT_ONE))
    page.wait_for_function(
        f"document.querySelector('{SAVE_ERROR}').textContent.includes('{STOP_FAILED_EN}')", timeout=WAIT_MS
    )
    assert page.locator(SAVE_ERROR).is_visible()
    assert page.locator(hand_over_stop(AGENT_ONE)).count() == 1


@pytest.mark.parametrize("width", STOP_CONTROL_VIEWPORTS)
def test_adr_0056_both_stop_controls_name_their_agent_post_the_same_clear_and_meet_touch_target(
    hub, page, slug, monkeypatch, width
):
    monkeypatch.setattr(storage, "AGENT_SILENCE_TIMEOUT_SECONDS", SILENCE_TIMEOUT_SECONDS)
    monkeypatch.setattr(storage, "utc_now", lambda: datetime.now(timezone.utc) + timedelta(seconds=SILENT_FOR_SECONDS))
    page.set_viewport_size({"width": width, "height": 900})
    posted = []
    page.route(CLEAR_ROUTE, lambda route: (posted.append(route.request.post_data_json), route.continue_()))
    open_doc(hub, page, slug)
    page.wait_for_selector(hand_over_stop(AGENT_ONE), timeout=WAIT_MS)
    minimum = STOP_CONTROL_VIEWPORTS[width]
    for selector, agent_id in ((hand_over_stop(AGENT_ONE), AGENT_ONE), (stop_button(AGENT_TWO), AGENT_TWO)):
        box = page.locator(selector).bounding_box()
        assert box["height"] >= minimum and box["width"] >= minimum
        assert page.locator(selector).get_attribute("data-agent") == agent_id
        assert agent_id in (page.locator(selector).get_attribute("aria-label") or page.locator(selector).inner_text())
    page.click(hand_over_stop(AGENT_ONE))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_ONE}]", state="detached", timeout=WAIT_MS)
    page.click(stop_button(AGENT_TWO))
    page.wait_for_selector(f"{LISTENER}[data-agent={AGENT_TWO}]", state="detached", timeout=WAIT_MS)
    assert posted == [{"doc": slug, "agent_id": AGENT_ONE}, {"doc": slug, "agent_id": AGENT_TWO}]
