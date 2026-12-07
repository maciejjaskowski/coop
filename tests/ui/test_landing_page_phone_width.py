import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
VIEWPORT_HEIGHT = 800
LEFT_PANE_WIDTH_PX = 384
SUBPIXEL_TOLERANCE_PX = 1
LEFT_PANE = "#left-pane"
WIDTHS_SCRIPT = "() => ({scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth})"
PANE_WIDTH_SCRIPT = "el => el.getBoundingClientRect().width"
LONG_TITLE = "x" * 80
THREAD_LINK = ".thread-link"
DOC_FRAME = "#doc-frame"
LIST_TOGGLE = "#toggle-left-pane"
TOUCH_TARGET_PX = 44
LAST_PHONE_WIDTH = 767
FIRST_TABLET_WIDTH = 768
NARROW_TOGGLE_WIDTH_PX = 16
RESIZE_SETTLED_SCRIPT = "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"


def open_landing_page(hub, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    page.goto(f"{hub.url}/")
    page.wait_for_selector(LEFT_PANE, timeout=RENDER_TIMEOUT_MS)


def test_landing_page_does_not_scroll_sideways_on_a_phone(hub, page):
    open_landing_page(hub, page, PHONE_WIDTH)
    widths = page.evaluate(WIDTHS_SCRIPT)
    assert widths["scroll"] <= widths["client"]


@pytest.mark.parametrize("width", [TABLET_WIDTH, DESKTOP_WIDTH])
def test_landing_page_keeps_the_thread_list_width_at_wide_viewports(hub, page, width):
    open_landing_page(hub, page, width)
    assert page.locator(LEFT_PANE).evaluate(PANE_WIDTH_SCRIPT) == pytest.approx(LEFT_PANE_WIDTH_PX, abs=SUBPIXEL_TOLERANCE_PX)


def test_landing_page_does_not_scroll_sideways_with_an_unbreakable_title(hub, page):
    page.request.post(f"{hub.url}/api/docs", data={"title": LONG_TITLE})
    page.set_viewport_size({"width": PHONE_WIDTH, "height": VIEWPORT_HEIGHT})
    page.goto(f"{hub.url}/")
    page.wait_for_selector(THREAD_LINK, timeout=RENDER_TIMEOUT_MS)
    widths = page.evaluate(WIDTHS_SCRIPT)
    assert widths["scroll"] <= widths["client"]


def test_a_thread_opens_with_a_visible_doc_view_on_a_phone(hub, page):
    page.request.post(f"{hub.url}/api/docs", data={"title": "Phone"})
    open_landing_page(hub, page, PHONE_WIDTH)
    page.locator(THREAD_LINK).first.click()
    page.wait_for_selector(DOC_FRAME, state="visible", timeout=RENDER_TIMEOUT_MS)
    assert page.locator(DOC_FRAME).evaluate(PANE_WIDTH_SCRIPT) > 0
    widths = page.evaluate(WIDTHS_SCRIPT)
    assert widths["scroll"] <= widths["client"]


def test_the_list_can_be_reopened_from_an_open_thread_on_a_phone(hub, page):
    page.request.post(f"{hub.url}/api/docs", data={"title": "Phone"})
    open_landing_page(hub, page, PHONE_WIDTH)
    page.locator(THREAD_LINK).first.click()
    page.wait_for_selector(DOC_FRAME, state="visible", timeout=RENDER_TIMEOUT_MS)
    toggle = page.locator(LIST_TOGGLE)
    assert toggle.bounding_box()["width"] >= TOUCH_TARGET_PX
    toggle.click()
    page.wait_for_selector(LEFT_PANE, state="visible", timeout=RENDER_TIMEOUT_MS)
    page.wait_for_function(f"({PANE_WIDTH_SCRIPT})(document.querySelector('{LEFT_PANE}')) > 0", timeout=RENDER_TIMEOUT_MS)
    assert page.locator(LEFT_PANE).is_visible()
    assert page.locator(LEFT_PANE).evaluate(PANE_WIDTH_SCRIPT) > 0


@pytest.mark.parametrize(
    ("width", "list_collapsed", "toggle_width"),
    [(LAST_PHONE_WIDTH, True, TOUCH_TARGET_PX), (FIRST_TABLET_WIDTH, False, NARROW_TOGGLE_WIDTH_PX)],
)
def test_the_phone_layout_switches_at_the_tailwind_md_breakpoint(hub, page, width, list_collapsed, toggle_width):
    page.request.post(f"{hub.url}/api/docs", data={"title": "Boundary"})
    open_landing_page(hub, page, width)
    page.locator(THREAD_LINK).first.click()
    page.wait_for_selector(DOC_FRAME, state="visible", timeout=RENDER_TIMEOUT_MS)
    assert (not page.locator(LEFT_PANE).is_visible()) is list_collapsed
    assert page.locator(LIST_TOGGLE).bounding_box()["width"] == toggle_width


def open_a_thread(hub, page, width):
    page.request.post(f"{hub.url}/api/docs", data={"title": "Resize"})
    open_landing_page(hub, page, width)
    page.locator(THREAD_LINK).first.click()
    page.wait_for_selector(DOC_FRAME, state="attached", timeout=RENDER_TIMEOUT_MS)


def resize(page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    page.evaluate(RESIZE_SETTLED_SCRIPT)


def test_the_list_collapses_and_reopens_when_the_window_crosses_the_breakpoint(hub, page):
    open_a_thread(hub, page, DESKTOP_WIDTH)
    assert page.locator(LEFT_PANE).is_visible()
    resize(page, LAST_PHONE_WIDTH)
    assert not page.locator(LEFT_PANE).is_visible()
    resize(page, FIRST_TABLET_WIDTH)
    assert page.locator(LEFT_PANE).is_visible()
    resize(page, LAST_PHONE_WIDTH)
    assert not page.locator(LEFT_PANE).is_visible()


def test_the_list_returns_to_the_stored_choice_after_a_phone_resize(hub, page):
    open_a_thread(hub, page, PHONE_WIDTH)
    assert not page.locator(LEFT_PANE).is_visible()
    resize(page, DESKTOP_WIDTH)
    assert page.locator(LEFT_PANE).is_visible()


def test_the_list_opens_on_a_phone_resize_without_an_open_thread_when_the_reader_collapsed_it(hub, page):
    open_landing_page(hub, page, DESKTOP_WIDTH)
    page.locator(LIST_TOGGLE).click()
    assert not page.locator(LEFT_PANE).is_visible()
    resize(page, LAST_PHONE_WIDTH)
    assert page.locator(LEFT_PANE).is_visible()
    resize(page, DESKTOP_WIDTH)
    assert not page.locator(LEFT_PANE).is_visible()


def test_a_resize_inside_the_phone_layout_keeps_a_list_the_reader_reopened(hub, page):
    open_a_thread(hub, page, DESKTOP_WIDTH)
    resize(page, PHONE_WIDTH)
    assert not page.locator(LEFT_PANE).is_visible()
    page.locator(LIST_TOGGLE).click()
    assert page.locator(LEFT_PANE).is_visible()
    resize(page, LAST_PHONE_WIDTH)
    assert page.locator(LEFT_PANE).is_visible()
