"""ADR 0053 and No lost communication principle: the failed-save message of Resolve goes away by a close button or by itself."""

import os
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from seeding import seed_doc

pytestmark = pytest.mark.ui

SAVE_ERROR = "#resolve-save-error"
DISMISS = f"{SAVE_ERROR} button.resolve-save-error-dismiss"
RESOLVE_BUTTON = "button.resolve-toggle"
SECTION_TITLES = ["Alpha", "Beta"]
VIEWPORT_WIDTHS = [375, 768, 1440]
PHONE_MAX_WIDTH = 768
VIEWPORT_HEIGHT = 800
WAIT_MS = 15000
CLOCK_PAUSE_LEAD_S = 1
SERVER_ERROR_STATUS = 500
TOUCH_MIN_PX = 44
DESKTOP_MIN_PX = 24
AUTO_DISMISS_JUST_BEFORE_MS = 7900
AUTO_DISMISS_JUST_AFTER_MS = 200
POLISH_BUTTON = "#language-switcher button[data-language='pl']"
POLISH_DISMISS_LABEL = "Zamknij"
SCREENSHOT_DIR = os.environ.get("DISMISS_TOAST_SHOTS_DIR")
EVENT_ORIGIN = "details[data-collapse-id]"
HOLD_LONGER_THAN_AUTO_DISMISS_MS = 20000
POLL_CYCLES_MS = 10000
POLL_ROUNDS = 4
POLL_SETTLE_MS = 300
TEXT_FIELD = "#thread-search-input"
POLISH_FAILED_SAVE_FRAGMENT = "Nie zapisano zmiany sekcji"


@pytest.fixture(params=VIEWPORT_WIDTHS)
def failed_save(hub, page, request):
    page.set_viewport_size({"width": request.param, "height": VIEWPORT_HEIGHT})
    slug = seed_doc("Toast", SECTION_TITLES)
    page.clock.install()
    page.clock.pause_at(datetime.now() + timedelta(seconds=CLOCK_PAUSE_LEAD_S))
    page.route("**/api/section/resolved", lambda route: route.fulfill(status=SERVER_ERROR_STATUS, body="{}"))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(EVENT_ORIGIN)
    page.locator(RESOLVE_BUTTON).first.click()
    page.locator(DISMISS).wait_for(timeout=WAIT_MS)
    return page, request.param


def shot(page, width, name):
    if SCREENSHOT_DIR:
        Path(SCREENSHOT_DIR).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SCREENSHOT_DIR) / f"{name}-{width}.png"))


def test_failed_save_message_has_a_close_button_that_removes_it_adr_0053(failed_save):
    page, width = failed_save
    shot(page, width, "toast-shown")
    assert page.locator(SAVE_ERROR).get_attribute("role") == "status"
    page.locator(DISMISS).click()

    assert page.locator(SAVE_ERROR).inner_text() == ""
    assert not page.locator(SAVE_ERROR).is_visible()
    shot(page, width, "toast-dismissed")


def test_failed_save_message_goes_away_by_itself_after_eight_seconds_adr_0053(failed_save):
    page, _ = failed_save
    page.clock.run_for(AUTO_DISMISS_JUST_BEFORE_MS)
    assert page.locator(DISMISS).count() == 1
    page.clock.run_for(AUTO_DISMISS_JUST_AFTER_MS)

    assert page.locator(SAVE_ERROR).inner_text() == ""


def test_close_button_label_comes_from_the_polish_catalog_adr_0053(failed_save):
    page, _ = failed_save
    page.locator(POLISH_BUTTON).click()
    page.locator(RESOLVE_BUTTON).nth(1).click()
    page.locator(DISMISS).wait_for(timeout=WAIT_MS)

    assert page.locator(DISMISS).get_attribute("aria-label") == POLISH_DISMISS_LABEL


def test_close_button_has_the_required_target_size_adr_0053(failed_save):
    page, width = failed_save
    box = page.locator(DISMISS).bounding_box()
    minimum = TOUCH_MIN_PX if width <= PHONE_MAX_WIDTH else DESKTOP_MIN_PX

    assert box["width"] >= minimum
    assert box["height"] >= minimum
    assert box["x"] + box["width"] <= width


def test_close_button_is_reachable_and_works_by_keyboard_adr_0053(failed_save):
    page, _ = failed_save
    for _ in range(page.evaluate("document.querySelectorAll('a, button, input, textarea, summary, [tabindex]').length")):
        if page.evaluate("document.activeElement.classList.contains('resolve-save-error-dismiss')"):
            break
        page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.classList.contains('resolve-save-error-dismiss')")
    page.keyboard.press("Enter")

    assert page.locator(SAVE_ERROR).inner_text() == ""


def test_next_resolve_click_still_clears_the_message_adr_0053(failed_save):
    page, _ = failed_save
    page.unroute("**/api/section/resolved")
    page.locator(RESOLVE_BUTTON).nth(1).click()
    page.locator(f"{SAVE_ERROR} button").wait_for(state="detached", timeout=WAIT_MS)

    assert page.locator(SAVE_ERROR).inner_text() == ""


def test_close_button_has_an_accessible_name_adr_0053(failed_save):
    page, _ = failed_save

    assert page.locator(DISMISS).get_attribute("aria-label") == "Dismiss"


def test_close_button_click_moves_focus_to_the_resolve_toggle_of_the_section_adr_0053(failed_save):
    page, _ = failed_save
    failed_section_id = page.locator(RESOLVE_BUTTON).first.get_attribute("data-section-id")
    page.locator(DISMISS).click()

    assert page.evaluate("document.activeElement.classList.contains('resolve-toggle')")
    assert page.evaluate("document.activeElement.dataset.sectionId") == failed_section_id


def test_escape_dismisses_the_message_and_moves_focus_to_the_resolve_toggle_adr_0053(failed_save):
    page, _ = failed_save
    failed_section_id = page.locator(RESOLVE_BUTTON).first.get_attribute("data-section-id")
    page.keyboard.press("Escape")

    assert page.locator(SAVE_ERROR).inner_text() == ""
    assert page.evaluate("document.activeElement.dataset.sectionId") == failed_section_id
    assert page.evaluate("document.activeElement.classList.contains('resolve-toggle')")


def test_timer_does_not_remove_the_message_while_it_is_hovered_adr_0053(failed_save):
    page, _ = failed_save
    page.locator(DISMISS).hover()
    page.clock.run_for(HOLD_LONGER_THAN_AUTO_DISMISS_MS)
    assert page.locator(DISMISS).count() == 1

    page.mouse.move(0, 0)
    page.clock.run_for(AUTO_DISMISS_JUST_BEFORE_MS)
    assert page.locator(DISMISS).count() == 1
    page.clock.run_for(AUTO_DISMISS_JUST_AFTER_MS)
    assert page.locator(SAVE_ERROR).inner_text() == ""


def test_timer_does_not_remove_the_message_while_the_close_button_has_focus_adr_0053(failed_save):
    page, _ = failed_save
    page.locator(DISMISS).focus()
    page.clock.run_for(HOLD_LONGER_THAN_AUTO_DISMISS_MS)
    assert page.locator(DISMISS).count() == 1

    page.locator(DISMISS).blur()
    page.clock.run_for(AUTO_DISMISS_JUST_BEFORE_MS)
    assert page.locator(DISMISS).count() == 1
    page.clock.run_for(AUTO_DISMISS_JUST_AFTER_MS)
    assert page.locator(SAVE_ERROR).inner_text() == ""


def test_failed_save_message_text_comes_from_the_polish_catalog_with_the_section_title_adr_0053(failed_save):
    page, _ = failed_save
    page.locator(POLISH_BUTTON).click()
    page.locator(RESOLVE_BUTTON).nth(1).click()
    page.locator(DISMISS).wait_for(timeout=WAIT_MS)

    assert POLISH_FAILED_SAVE_FRAGMENT in page.locator(SAVE_ERROR).inner_text()
    assert "Beta" in page.locator(SAVE_ERROR).inner_text()


def test_focus_stays_on_the_resolve_toggle_after_the_next_state_refresh_adr_0053(failed_save):
    page, _ = failed_save
    failed_section_id = page.locator(RESOLVE_BUTTON).first.get_attribute("data-section-id")
    page.keyboard.press("Escape")
    for _ in range(POLL_ROUNDS):
        page.clock.run_for(POLL_CYCLES_MS)
        page.wait_for_timeout(POLL_SETTLE_MS)

    assert page.evaluate("document.activeElement.classList.contains('resolve-toggle')")
    assert page.evaluate("document.activeElement.dataset.sectionId") == failed_section_id


def test_escape_typed_in_a_text_field_does_not_dismiss_the_message_adr_0053(failed_save):
    page, _ = failed_save
    page.locator(TEXT_FIELD).focus()
    page.keyboard.press("Escape")

    assert page.locator(DISMISS).count() == 1
