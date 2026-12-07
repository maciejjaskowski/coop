"""ADR 0053: Resolve and Unresolve a section, and Hide outdated collapses Resolved sections."""

import pytest

pytestmark = pytest.mark.ui

SECTION_TITLES = ["Alpha", "Beta", "Gamma"]
DETAILS = "details[data-collapse-id]"
HIDE_OUTDATED = "#hide-outdated"
EXPAND_ALL = "#expand-all"
RESOLVE_BUTTON = "button.resolve-toggle"
RESOLVED_CHIP = "[data-resolved-chip]"
WAIT_MS = 15000
SAVE_ERROR = "#resolve-save-error"
MANY_SECTIONS = 12
FAILING_SECTION_INDEX = 9
VIEWPORT_HEIGHT = 800
VIEWPORT_WIDTHS = [375, 768, 1440]
POLL_WAIT_MS = 15000
SERVER_ERROR_STATUS = 500
AGENT_REPLY = "agent reply text"
FINISHED = "finished"
DEFAULT_SECTION_IDS = ["general", "artifacts"]
SHARED_NOTE_ID = "notatka-wspolna"
DESKTOP_MIN_TARGET_PX = 24
TOUCH_MIN_TARGET_PX = 44
TOUCH_VIEWPORT = {"width": 375, "height": 800}


@pytest.fixture
def thread(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Resolve"}).json()["slug"]
    ids = [
        page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": title}).json()["id"]
        for title in SECTION_TITLES
    ]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(DETAILS)
    return slug, ids


def details_of(page, section_id):
    return page.locator(f"details[data-collapse-id='{section_id}']")


def resolve_button(page, section_id):
    return details_of(page, section_id).locator(RESOLVE_BUTTON)


def wait_for_save_error(page):
    page.wait_for_function("selector => document.querySelector(selector).innerText.length > 0", arg=SAVE_ERROR, timeout=WAIT_MS)


def fail_saves(page):
    page.route("**/api/section/resolved", lambda route: route.fulfill(status=SERVER_ERROR_STATUS, body="{}"))


def is_open(page, section_id):
    return details_of(page, section_id).evaluate("el => el.open")


def stored_resolved(hub, page, slug, section_id):
    sections = page.request.get(f"{hub.url}/api/state?doc={slug}").json()["sections"]
    return next(section for section in sections if section["id"] == section_id).get("resolved")


def test_resolve_marks_section_resolved_and_unresolve_clears_it_adr_0053(hub, page, thread):
    slug, ids = thread
    resolve_button(page, ids[0]).click()

    details_of(page, ids[0]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)
    assert resolve_button(page, ids[0]).inner_text() == "Unresolve"
    assert is_open(page, ids[0])
    assert stored_resolved(hub, page, slug, ids[0]) is True

    resolve_button(page, ids[0]).click()
    page.wait_for_function("id => !document.querySelector(`details[data-collapse-id='${id}'] [data-resolved-chip]`)", arg=ids[0], timeout=WAIT_MS)
    assert resolve_button(page, ids[0]).inner_text() == "Resolve"
    assert stored_resolved(hub, page, slug, ids[0]) is False


def test_hide_outdated_collapses_exactly_the_resolved_sections_adr_0053(hub, page, thread):
    slug, ids = thread
    default_states = [is_open(page, section_id) for section_id in DEFAULT_SECTION_IDS]
    resolve_button(page, ids[1]).click()
    details_of(page, ids[1]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)
    page.locator(HIDE_OUTDATED).click()

    assert [is_open(page, section_id) for section_id in ids] == [True, False, True]
    assert [is_open(page, section_id) for section_id in DEFAULT_SECTION_IDS] == default_states


def test_resolved_state_survives_a_reload_adr_0053(hub, page, thread):
    slug, ids = thread
    resolve_button(page, ids[0]).click()
    details_of(page, ids[0]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)
    page.wait_for_function(
        "([hubUrl, slug, id]) => fetch(`${hubUrl}/api/state?doc=${slug}`).then(r => r.json()).then(s => s.sections.find(x => x.id === id).resolved === true)",
        arg=[hub.url, slug, ids[0]],
        timeout=WAIT_MS,
    )
    page.reload()
    page.wait_for_selector(DETAILS)

    assert details_of(page, ids[0]).locator(RESOLVED_CHIP).count() == 1
    assert resolve_button(page, ids[0]).inner_text() == "Unresolve"


def test_general_artifacts_and_shared_note_have_no_resolve_button_adr_0053(hub, page, thread):
    for section_id in [*DEFAULT_SECTION_IDS, SHARED_NOTE_ID]:
        assert page.locator(f"[data-section-id='{section_id}'] {RESOLVE_BUTTON}").count() == 0
    assert page.locator(RESOLVE_BUTTON).count() == len(SECTION_TITLES)


def test_finished_section_that_is_not_resolved_is_not_hidden_adr_0053(hub, page, thread):
    slug, ids = thread
    page.request.post(
        f"{hub.url}/api/reply",
        data={"doc": slug, "section_id": ids[0], "text": AGENT_REPLY, "implementation_status": FINISHED},
    )
    page.wait_for_selector(f"text={AGENT_REPLY}", timeout=WAIT_MS)
    page.locator(EXPAND_ALL).click()
    page.locator(HIDE_OUTDATED).click()

    assert is_open(page, ids[0])


def test_agent_reply_reopens_a_collapsed_resolved_section_with_the_updated_dot_adr_0053(hub, page, thread):
    slug, ids = thread
    resolve_button(page, ids[0]).click()
    details_of(page, ids[0]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)
    page.locator(HIDE_OUTDATED).click()
    page.request.post(f"{hub.url}/api/reply", data={"doc": slug, "section_id": ids[0], "text": AGENT_REPLY})

    details_of(page, ids[0]).locator(".collapse-updated-dot:not(.hidden)").wait_for(state="attached", timeout=WAIT_MS)
    page.wait_for_function("id => !document.querySelector(`details[data-collapse-id='${id}'] [data-resolved-chip]`)", arg=ids[0], timeout=WAIT_MS)
    assert not is_open(page, ids[0])
    assert resolve_button(page, ids[0]).inner_text() == "Resolve"


def test_resolve_button_is_a_large_enough_target_adr_0053(hub, page, thread):
    slug, ids = thread
    desktop = resolve_button(page, ids[0]).bounding_box()
    page.set_viewport_size(TOUCH_VIEWPORT)
    touch = resolve_button(page, ids[0]).bounding_box()

    assert desktop["width"] >= DESKTOP_MIN_TARGET_PX and desktop["height"] >= DESKTOP_MIN_TARGET_PX
    assert touch["width"] >= TOUCH_MIN_TARGET_PX and touch["height"] >= TOUCH_MIN_TARGET_PX


ACTIVE_IS_TOGGLE = "() => document.activeElement.classList.contains('resolve-toggle')"
ACTIVE_SECTION_ID = "() => document.activeElement.dataset.sectionId"
MAX_TAB_PRESSES = 80
FOCUS_OUTLINE_WIDTH = "2px"
RESOLVED_SECTION_TERM = "Resolved section"


def test_keyboard_resolve_keeps_focus_on_the_same_button_adr_0053(hub, page, thread):
    slug, ids = thread
    resolve_button(page, ids[1]).focus()
    page.keyboard.press("Enter")
    details_of(page, ids[1]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)

    assert page.evaluate(ACTIVE_IS_TOGGLE)
    assert page.evaluate(ACTIVE_SECTION_ID) == ids[1]
    assert resolve_button(page, ids[1]).inner_text() == "Unresolve"

    page.keyboard.press("Enter")
    page.wait_for_function("id => !document.querySelector(`details[data-collapse-id='${id}'] [data-resolved-chip]`)", arg=ids[1], timeout=WAIT_MS)
    assert page.evaluate(ACTIVE_SECTION_ID) == ids[1]


def test_button_and_chip_name_the_resolved_section_adr_0053(hub, page, thread):
    slug, ids = thread
    for expected in ("Mark this section as a Resolved section",):
        assert resolve_button(page, ids[0]).get_attribute("aria-label") == expected
        assert resolve_button(page, ids[0]).get_attribute("title") == expected
    resolve_button(page, ids[0]).click()
    chip = details_of(page, ids[0]).locator(RESOLVED_CHIP)
    chip.wait_for(timeout=WAIT_MS)

    assert chip.get_attribute("aria-label") == RESOLVED_SECTION_TERM
    assert chip.get_attribute("title") == RESOLVED_SECTION_TERM
    assert RESOLVED_SECTION_TERM in resolve_button(page, ids[0]).get_attribute("aria-label")


def test_tab_key_reaches_the_resolve_button_with_a_visible_focus_ring_adr_0053(hub, page, thread):
    slug, ids = thread
    for _ in range(MAX_TAB_PRESSES):
        page.keyboard.press("Tab")
        if page.evaluate(ACTIVE_IS_TOGGLE):
            break

    assert page.evaluate(ACTIVE_IS_TOGGLE)
    outline = page.evaluate("() => { const s = getComputedStyle(document.activeElement); return [s.outlineStyle, s.outlineWidth]; }")
    assert outline == ["solid", FOCUS_OUTLINE_WIDTH]


def test_failed_save_reverts_the_optimistic_resolve_adr_0053(hub, page, thread):
    slug, ids = thread
    page.route("**/api/section/resolved", lambda route: route.abort())
    resolve_button(page, ids[0]).click()
    page.wait_for_function(
        "id => document.querySelector(`details[data-collapse-id='${id}'] button.resolve-toggle`).innerText === 'Resolve'",
        arg=ids[0],
        timeout=WAIT_MS,
    )

    assert details_of(page, ids[0]).locator(RESOLVED_CHIP).count() == 0


def test_failed_save_shows_a_status_message_naming_the_section_adr_0053(hub, page, thread):
    _, ids = thread
    fail_saves(page)
    resolve_button(page, ids[0]).click()
    wait_for_save_error(page)

    message = page.locator(SAVE_ERROR)
    assert message.get_attribute("role") == "status"
    expected_text = page.evaluate("title => t('resolve.save_failed', { title })", SECTION_TITLES[0])
    assert SECTION_TITLES[0] in expected_text
    assert message.get_by_text(expected_text, exact=True).count() == 1
    assert resolve_button(page, ids[0]).inner_text() == "Resolve"
    assert details_of(page, ids[0]).locator(RESOLVED_CHIP).count() == 0


def test_failed_save_message_escapes_the_section_title_adr_0053(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Escape"}).json()["slug"]
    section_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": "<b id=injected>x</b>"}).json()["id"]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(DETAILS)
    page.route("**/api/section/resolved", lambda route: route.abort())
    resolve_button(page, section_id).click()
    wait_for_save_error(page)

    assert page.locator("#injected").count() == 0
    assert "<b id=injected>" in page.locator(SAVE_ERROR).inner_text()


def test_successful_save_shows_no_message_adr_0053(hub, page, thread):
    _, ids = thread
    resolve_button(page, ids[0]).click()
    details_of(page, ids[0]).locator(RESOLVED_CHIP).wait_for(timeout=WAIT_MS)

    assert page.locator(SAVE_ERROR).inner_text() == ""


def long_thread(hub, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Long"}).json()["slug"]
    ids = [
        page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": f"Section {number}"}).json()["id"]
        for number in range(MANY_SECTIONS)
    ]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(DETAILS)
    return slug, ids


@pytest.mark.parametrize("width", VIEWPORT_WIDTHS)
def test_failed_save_message_is_in_the_viewport_for_a_section_far_down_adr_0053(hub, page, width):
    _, ids = long_thread(hub, page, width)
    fail_saves(page)
    button = resolve_button(page, ids[FAILING_SECTION_INDEX])
    button.scroll_into_view_if_needed()
    button.click()
    wait_for_save_error(page)

    box = page.locator(SAVE_ERROR).bounding_box()
    assert box["y"] >= 0
    assert box["y"] + box["height"] <= VIEWPORT_HEIGHT
    assert button.inner_text() == "Resolve"


def test_failed_save_message_does_not_move_the_page_adr_0053(hub, page, thread):
    _, ids = thread
    before = details_of(page, ids[0]).bounding_box()
    fail_saves(page)
    resolve_button(page, ids[0]).click()
    wait_for_save_error(page)

    assert details_of(page, ids[0]).bounding_box() == before


def test_focus_returns_to_the_resolve_button_after_a_failed_save_adr_0053(hub, page, thread):
    _, ids = thread
    fail_saves(page)
    resolve_button(page, ids[0]).click()
    wait_for_save_error(page)

    assert page.evaluate("document.activeElement.dataset.sectionId") == ids[0]
    assert page.evaluate("document.activeElement.classList.contains('resolve-toggle')")


def test_failed_save_message_survives_a_poll_re_render_adr_0053(hub, page, thread):
    slug, ids = thread
    fail_saves(page)
    resolve_button(page, ids[0]).click()
    wait_for_save_error(page)
    message = page.locator(SAVE_ERROR).inner_text()
    page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": "Delta"})
    details_count = page.locator(DETAILS).count()
    page.wait_for_function("count => document.querySelectorAll('details[data-collapse-id]').length > count", arg=details_count, timeout=POLL_WAIT_MS)

    assert page.locator(SAVE_ERROR).inner_text() == message
