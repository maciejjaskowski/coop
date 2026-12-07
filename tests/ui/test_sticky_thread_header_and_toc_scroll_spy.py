import time

import pytest
from fastapi.testclient import TestClient
from seeding import COMMENT_BOX, seed_doc

from interactive_docs.app import app

pytestmark = pytest.mark.ui

THREAD_TITLE = "Sticky Header Check"
PURPOSE_LINE = "Decide the rollout plan"
SHARED_NOTE_TEXT = f"# Notes\n\n{PURPOSE_LINE}\n\nMore detail below."
REAL_SECTION_TITLES = ["Looks good", "Pricing", "Rollout", "Risks", "Costs", "Staffing"]
SECTION_BODY_HTML = "<p>filler</p>" * 40
REAL_SECTION_BODIES = [(title, SECTION_BODY_HTML) for title in REAL_SECTION_TITLES]
VIEWPORTS = [(1024, 700), (1280, 720), (1440, 900), (1920, 1080)]
XL_WIDTH = 1280
SCROLL_SPY_MARGIN_PX = 16
SUB_PIXEL_TOLERANCE_PX = 1
MID_SCROLL_FRACTION = 0.5
COMMENT_BOX_MAX_HEIGHT_PX = 48
PINNED_EXPANDED_MIN_HEIGHT_PX = 100
THREAD_BAR_MAX_HEIGHT_PX = 56
SPY_UPDATE_BUDGET_MS = 200
SETTLE_MS = 100
SCROLL_FRACTIONS = [0, 0.3, 0.6]
THREAD_BAR = "#thread-bar"
BAR_SECTION = "#thread-bar-section"
BAR_TITLE = "#thread-bar-title"
BAR_PURPOSE = "#thread-purpose"

CURRENT_WRAP_JS = """margin => {
  const pinned = document.getElementById('pinned-note');
  const pinnedBottom = pinned.classList.contains('hidden') ? 0 : pinned.getBoundingClientRect().bottom;
  const line = Math.max(document.getElementById('thread-bar').getBoundingClientRect().bottom, pinnedBottom) + margin;
  const wraps = [...document.querySelectorAll('.section-wrap')]
    .filter(w => !w.dataset.wrapId.startsWith('note:'))
    .map(w => ({id: w.dataset.wrapId, r: w.getBoundingClientRect()}));
  const passed = wraps.filter(w => w.r.top <= line);
  return (passed.length ? passed[passed.length - 1] : wraps[0]).id;
}"""
CONTENT_LEFTS_JS = """() => [...document.querySelectorAll('#columns .section-wrap')]
  .map(e => e.getBoundingClientRect().left)"""


@pytest.fixture
def api(hub):
    return TestClient(app)


def create_thread(api, title, note=None, section_bodies=()):
    bodies = dict(section_bodies)
    created = seed_doc(title, list(bodies), bodies.__getitem__)
    if note is not None:
        api.put("/api/shared-note", json={"doc": created, "text": note})
    return created


@pytest.fixture
def slug(api):
    return create_thread(api, THREAD_TITLE, note=SHARED_NOTE_TEXT, section_bodies=REAL_SECTION_BODIES)


def open_thread(browser, hub, slug, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(".section-wrap")
    return page


def scroll_to_fraction(page, fraction):
    page.evaluate(
        "f => window.scrollTo(0, f * (document.documentElement.scrollHeight - innerHeight))", fraction
    )


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_thread_bar_is_slim_and_shows_title_at_every_scroll_adr_none(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    for fraction in SCROLL_FRACTIONS:
        scroll_to_fraction(page, fraction)
        box = page.locator(THREAD_BAR).bounding_box()
        assert box["y"] == 0
        assert box["height"] <= THREAD_BAR_MAX_HEIGHT_PX
        assert page.inner_text(BAR_TITLE) == THREAD_TITLE
        assert page.inner_text(BAR_PURPOSE) == PURPOSE_LINE


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_current_section_matches_section_in_view_and_is_highlighted(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    for fraction in SCROLL_FRACTIONS:
        scroll_to_fraction(page, fraction)
        page.wait_for_timeout(SETTLE_MS)
        expected_id = page.evaluate(CURRENT_WRAP_JS, SCROLL_SPY_MARGIN_PX)
        expected_title = page.evaluate(
            "id => lastState.sections.find(s => s.id === id).title", expected_id
        )
        page.wait_for_function(
            "t => document.getElementById('thread-bar-section').textContent === t",
            arg=expected_title,
            timeout=SPY_UPDATE_BUDGET_MS,
        )
        assert page.inner_text(BAR_SECTION) == expected_title
        assert page.get_attribute(f"#toc a[data-toc-id='{expected_id}']", "aria-current") == "location"
        assert page.locator("#toc a[aria-current]").count() == 1
        assert page.locator("#toc-select").input_value() == expected_id


def test_scroll_spy_updates_within_budget(browser, hub, slug):
    page = open_thread(browser, hub, slug, XL_WIDTH, 720)
    scroll_to_fraction(page, 0)
    before = page.inner_text(BAR_SECTION)
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    started = time.monotonic()
    page.wait_for_function(
        "b => document.getElementById('thread-bar-section').textContent !== b", arg=before,
        timeout=SPY_UPDATE_BUDGET_MS,
    )
    assert (time.monotonic() - started) * 1000 <= SPY_UPDATE_BUDGET_MS
    assert page.inner_text(BAR_SECTION) == REAL_SECTION_TITLES[-1]


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_contents_reachable_at_every_width(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    assert page.is_visible("#toc-panel") == (width >= XL_WIDTH)
    assert page.is_visible("#toc-select") == (width < XL_WIDTH)
    if width < XL_WIDTH:
        page.select_option("#toc-select", label="Pricing")
        page.wait_for_function(
            "() => document.getElementById('thread-bar-section').textContent === 'Pricing'"
        )


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_bar_does_not_overlap_contents_panel_or_page_content(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    for fraction in SCROLL_FRACTIONS:
        scroll_to_fraction(page, fraction)
        bar_bottom = page.evaluate("document.getElementById('thread-bar').getBoundingClientRect().bottom")
        if page.is_visible("#toc-panel"):
            panel = page.evaluate("(() => { const r = document.getElementById('toc-panel').getBoundingClientRect(); return {top: r.top, right: r.right, bottom: r.bottom}; })()")
            assert panel["top"] >= bar_bottom
            assert panel["bottom"] <= height
            assert all(left >= panel["right"] for left in page.evaluate(CONTENT_LEFTS_JS))
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


def test_jump_from_contents_lands_below_the_bar(browser, hub, slug):
    page = open_thread(browser, hub, slug, XL_WIDTH, 720)
    page.click("#toc a[data-toc-id='risks']")
    page.wait_for_function("() => document.getElementById('thread-bar-section').textContent === 'Risks'")
    wait_until_scroll_settled(page)
    top = page.evaluate("document.querySelector('.section-wrap[data-wrap-id=risks]').getBoundingClientRect().top")
    assert top >= THREAD_BAR_MAX_HEIGHT_PX


def test_contents_collapse_still_remembered(browser, hub, slug):
    page = open_thread(browser, hub, slug, 1440, 900)
    page.click("#toc-toggle")
    page.reload()
    assert not page.is_visible("#toc-panel")


def test_purpose_line_is_hidden_without_shared_note(browser, hub, api):
    empty = create_thread(api, "No note")
    page = open_thread(browser, hub, empty, XL_WIDTH, 720)
    assert not page.is_visible(BAR_PURPOSE)


def test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top(browser, hub, api):
    created = create_thread(api, "No note", section_bodies=REAL_SECTION_BODIES)
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    for default_id in ("general", "artifacts"):
        assert not page.evaluate(f"document.querySelector('details[data-collapse-id={default_id}]').open")
    heading_bottom = page.evaluate(
        "document.querySelector('.section-wrap[data-wrap-id=looks-good] summary').getBoundingClientRect().bottom"
    )
    assert heading_bottom <= page.viewport_size["height"]


def test_default_section_with_a_comment_stays_open(browser, hub, api):
    created = create_thread(api, "Touched", section_bodies=[("Real", "<p>real</p>")])
    api.post("/api/reply", json={"doc": created, "section_id": "general", "text": "hello"})
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    assert page.evaluate("document.querySelector('details[data-collapse-id=general]').open")


def test_comment_box_is_compact(browser, hub, slug):
    page = open_thread(browser, hub, slug, XL_WIDTH, 720)
    height = page.locator(COMMENT_BOX).first.evaluate("e => e.offsetHeight")
    assert height <= COMMENT_BOX_MAX_HEIGHT_PX


PINNED_NOTE = "#pinned-note"
PINNED_TOGGLE = "[data-pinned-note-toggle]"
STACKED_VIEWPORTS = [(1280, 720), (1024, 700)]
LONG_NOTE_LINES = 60
EXPANDED_PINNED_NOTE_TEXT = "\n\n".join(f"Note paragraph {n}" for n in range(LONG_NOTE_LINES))
TARGET_SECTION_TITLE = "Rollout"
LANDING_SETTLE_MS = 1200
PURPOSE_MARKUP_NOTE = "# Heading\n<img src=x onerror=window.purposeXss=1> Plan"


def sticky_bottom(page):
    return page.evaluate(
        """() => {
          const pinned = document.getElementById('pinned-note');
          const pinnedBottom = pinned.classList.contains('hidden') ? 0 : pinned.getBoundingClientRect().bottom;
          return Math.max(document.getElementById('thread-bar').getBoundingClientRect().bottom, pinnedBottom);
        }"""
    )


def wait_until_scroll_settled(page):
    page.wait_for_function(
        """() => {
          const now = scrollY;
          const settled = window.__lastScrollY === now;
          window.__lastScrollY = now;
          return settled;
        }""",
        polling=LANDING_SETTLE_MS,
    )


def click_contents_entry(page, title):
    page.evaluate("t => { const s = lastState.sections.find(x => x.title === t); scrollToSection(s.id); }", title)
    wait_until_scroll_settled(page)


def target_wrap_top(page, title):
    return page.evaluate(
        "t => document.querySelector(`.section-wrap[data-wrap-id=\"${lastState.sections.find(x => x.title === t).id}\"]`).getBoundingClientRect().top",
        title,
    )


@pytest.mark.parametrize("width,height", STACKED_VIEWPORTS)
def test_thread_bar_sits_below_collapsed_pinned_note(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    scroll_to_fraction(page, MID_SCROLL_FRACTION)
    bar = page.locator(THREAD_BAR).bounding_box()
    pinned = page.locator(PINNED_NOTE).bounding_box()
    assert bar["y"] == 0
    assert pinned["y"] >= bar["y"] + bar["height"]
    assert page.evaluate("getComputedStyle(document.getElementById('pinned-note')).position") == "sticky"


@pytest.mark.parametrize("width,height", STACKED_VIEWPORTS)
def test_contents_click_lands_below_both_bars_with_collapsed_pinned_note(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    click_contents_entry(page, TARGET_SECTION_TITLE)
    assert target_wrap_top(page, TARGET_SECTION_TITLE) >= sticky_bottom(page) - SUB_PIXEL_TOLERANCE_PX
    assert page.inner_text(BAR_SECTION) == TARGET_SECTION_TITLE


@pytest.mark.parametrize("width,height", STACKED_VIEWPORTS)
def test_contents_click_lands_below_both_bars_with_expanded_pinned_note(browser, hub, api, width, height):
    created = create_thread(api, THREAD_TITLE, note=EXPANDED_PINNED_NOTE_TEXT, section_bodies=REAL_SECTION_BODIES)
    page = open_thread(browser, hub, created, width, height)
    page.click(PINNED_TOGGLE)
    page.wait_for_function("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pinned-note-height')) > " + str(PINNED_EXPANDED_MIN_HEIGHT_PX))
    click_contents_entry(page, TARGET_SECTION_TITLE)
    pinned = page.locator(PINNED_NOTE).bounding_box()
    bar = page.locator(THREAD_BAR).bounding_box()
    assert pinned["y"] >= bar["y"] + bar["height"]
    assert target_wrap_top(page, TARGET_SECTION_TITLE) >= sticky_bottom(page) - SUB_PIXEL_TOLERANCE_PX
    assert page.inner_text(BAR_SECTION) == TARGET_SECTION_TITLE


def test_without_pinned_note_thread_bar_is_alone_at_top(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, section_bodies=REAL_SECTION_BODIES)
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    assert page.locator(PINNED_NOTE).is_hidden()
    assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--pinned-note-height').trim()") == "0px"
    click_contents_entry(page, TARGET_SECTION_TITLE)
    bar_bottom = page.locator(THREAD_BAR).bounding_box()["height"]
    assert target_wrap_top(page, TARGET_SECTION_TITLE) >= bar_bottom - SUB_PIXEL_TOLERANCE_PX


def test_purpose_line_is_escaped_text_not_markup(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, note=PURPOSE_MARKUP_NOTE)
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    page.wait_for_function("document.getElementById('thread-purpose').textContent !== ''")
    assert page.evaluate("window.purposeXss") is None
    assert page.evaluate("document.querySelectorAll('#thread-purpose *').length") == 0


SHORT_TAIL_TITLE = "Tiny Last"
LONG_SECTION_BODY_HTML = "<p>filler</p>" * 80
FOCUS_SWEEP_STOPS = 30
FOCUS_VIEWPORTS = [(1280, 720), (375, 800)]
SECTION_MARKDOWN_NOTE = "# Notes\n\n**Goal:** ship [the plan](https://example.com) with `care`**"
CLEANED_PURPOSE = "Goal: ship the plan with care"
RESTORED_DRAFT = "unsent thought"
FOCUS_OBSCURED_JS = """() => {
  const el = document.activeElement;
  if (!el || el === document.body || el.closest('#thread-bar, #pinned-note')) return null;
  const rect = el.getBoundingClientRect();
  if (!rect.width || !rect.height) return null;
  const pinned = document.getElementById('pinned-note');
  const pinnedBottom = pinned.classList.contains('hidden') ? 0 : pinned.getBoundingClientRect().bottom;
  const top = Math.max(rect.top, document.getElementById('thread-bar').getBoundingClientRect().bottom, pinnedBottom);
  const bottom = Math.min(rect.bottom, innerHeight);
  if (bottom <= top) return {tag: el.outerHTML.slice(0, 120), obscured: true};
  const hit = document.elementFromPoint(Math.min(Math.max(rect.left + rect.width / 2, 0), innerWidth - 1), (top + bottom) / 2);
  return {tag: el.outerHTML.slice(0, 120), obscured: !!(hit && hit.closest('#thread-bar, #pinned-note'))};
}"""


def sweep_focus(page):
    obscured = []
    for _ in range(FOCUS_SWEEP_STOPS):
        page.keyboard.press("Tab")
        page.wait_for_timeout(SETTLE_MS)
        result = page.evaluate(FOCUS_OBSCURED_JS)
        if result and result["obscured"]:
            obscured.append(result["tag"])
    return obscured


@pytest.mark.parametrize("width,height", FOCUS_VIEWPORTS)
def test_tab_focus_is_never_hidden_behind_the_bars(browser, hub, slug, width, height):
    page = open_thread(browser, hub, slug, width, height)
    assert sweep_focus(page) == []


@pytest.mark.parametrize("width,height", FOCUS_VIEWPORTS)
def test_tab_focus_is_never_hidden_behind_the_bar_without_a_note(browser, hub, api, width, height):
    created = create_thread(api, THREAD_TITLE, section_bodies=REAL_SECTION_BODIES)
    page = open_thread(browser, hub, created, width, height)
    assert sweep_focus(page) == []


def test_last_section_is_current_at_page_bottom_even_when_short(browser, hub, api):
    created = create_thread(
        api,
        THREAD_TITLE,
        section_bodies=[("Big One", LONG_SECTION_BODY_HTML), ("Big Two", LONG_SECTION_BODY_HTML), (SHORT_TAIL_TITLE, "<p>tail</p>")],
    )
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    scroll_to_fraction(page, 1)
    page.wait_for_function(
        "t => document.getElementById('thread-bar-section').textContent === t", arg=SHORT_TAIL_TITLE, timeout=SPY_UPDATE_BUDGET_MS
    )
    assert page.get_attribute("#toc a[aria-current=location]", "data-toc-id") == page.evaluate(
        "t => lastState.sections.find(s => s.title === t).id", SHORT_TAIL_TITLE
    )
    assert page.evaluate("document.getElementById('toc-select').selectedOptions[0].textContent") == SHORT_TAIL_TITLE


def test_restored_draft_opens_its_collapsed_default_section(browser, hub, api, sensitive_mode_off):
    from interactive_docs import storage

    created = create_thread(api, THREAD_TITLE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    assert not page.evaluate("document.querySelector('details[data-collapse-id=general]').open")
    page.evaluate(
        "([key, text]) => localStorage.setItem(key, JSON.stringify({general: text}))",
        [f"{storage.DRAFTS.storage_key_prefix}:{created}", RESTORED_DRAFT],
    )
    page.reload()
    page.wait_for_selector(".section-wrap")
    page.wait_for_function("document.querySelector('details[data-collapse-id=general]').open")
    assert page.locator("textarea[data-compose-for=general]").input_value() == RESTORED_DRAFT
    assert page.locator("textarea[data-compose-for=general]").is_visible()


def test_untouched_default_section_hints_how_to_comment(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    hint = page.locator("details[data-collapse-id=general] .default-section-hint")
    assert hint.is_visible()
    page.click("details[data-collapse-id=general] summary")
    assert hint.is_hidden()


def test_purpose_line_strips_inline_markdown(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, note=SECTION_MARKDOWN_NOTE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    page.wait_for_function("document.getElementById('thread-purpose').textContent !== ''")
    assert page.inner_text(BAR_PURPOSE) == CLEANED_PURPOSE


def test_purpose_line_hides_while_collapsed_pinned_note_repeats_it(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, note=PURPOSE_LINE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    page.wait_for_selector(PINNED_NOTE)
    assert page.locator(BAR_PURPOSE).is_hidden()
    assert PURPOSE_LINE in page.inner_text("[data-pinned-note-line]")
    page.click(PINNED_TOGGLE)
    assert page.locator(BAR_PURPOSE).is_visible()
    assert page.inner_text(BAR_PURPOSE) == PURPOSE_LINE


RELOAD_COUNT = 4
DEFAULT_SECTION_IDS = ["general", "artifacts"]
OPEN_STATE_JS = "id => document.querySelector(`details[data-collapse-id=${id}]`).open"
STORED_COLLAPSED_JS = "([slug, id]) => JSON.parse(localStorage.getItem('interactive-doc-collapse:' + slug))[id].collapsed"


def test_untouched_default_sections_stay_collapsed_across_reloads(browser, hub, api):
    created = create_thread(api, THREAD_TITLE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    for _ in range(RELOAD_COUNT):
        for section_id in DEFAULT_SECTION_IDS:
            assert not page.evaluate(OPEN_STATE_JS, section_id)
            assert page.evaluate(STORED_COLLAPSED_JS, [created, section_id])
        page.reload()
        page.wait_for_selector(".section-wrap")
        page.wait_for_timeout(SETTLE_MS)


def test_restored_draft_opens_only_its_own_section(browser, hub, api, sensitive_mode_off):
    from interactive_docs import storage

    created = create_thread(api, THREAD_TITLE, section_bodies=[("Real", SECTION_BODY_HTML)])
    page = open_thread(browser, hub, created, XL_WIDTH, 720)
    page.evaluate(
        "([key, text]) => localStorage.setItem(key, JSON.stringify({general: text}))",
        [f"{storage.DRAFTS.storage_key_prefix}:{created}", RESTORED_DRAFT],
    )
    for _ in range(RELOAD_COUNT):
        page.reload()
        page.wait_for_selector(".section-wrap")
        page.wait_for_timeout(SETTLE_MS)
        assert page.evaluate(OPEN_STATE_JS, "general")
        assert not page.evaluate(OPEN_STATE_JS, "artifacts")
