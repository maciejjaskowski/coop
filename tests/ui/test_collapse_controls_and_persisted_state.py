import json

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

SECTION_TITLES = ["Alpha", "Beta", "Gamma", "Delta"]
DEFAULT_SECTION_COUNT = 2
SUMMARY_CLICK_POSITION = {"x": 600, "y": 10}
STICKY_TOLERANCE_PX = 1
CORRUPT_STORAGE_VALUES = ["42", "true", '{"a": 1}', "null", "[1, 2]", '"text"', "{not json"]
REPLY_FOLD_KEY_PREFIX = "interactive-doc-reply-fold:"
BAR_SECTION = "#thread-bar-section"
TOC_LINKS = "#toc a[data-toc-id]"
WAIT_MS = 15000
SHEET_PAGE_WIDTH = 375
REPLY_TEXT = "agent reply text"
COLLAPSE_KEY_PREFIX = "interactive-doc-collapse:"
AUTO_OPEN_KEY = "coop.collapse.autoOpenOnReply"
DETAILS = "details[data-collapse-id]"
UPDATED_DOT = ".collapse-updated-dot:not(.hidden)"
COLLAPSE_ALL = "#collapse-all"
EXPAND_ALL = "#expand-all"
AUTO_OPEN = "#auto-open-on-reply"
BUBBLE = "[data-entry-id]"
FOLD_TOGGLE = ".reply-fold-toggle"
STICKY_BAR_IDS = ["thread-bar", "pinned-note"]


@pytest.fixture
def thread(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Collapse"}).json()["slug"]
    section_ids = [
        page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": title}).json()["id"]
        for title in SECTION_TITLES
    ]
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(DETAILS)
    return slug, section_ids


def details_of(page, section_id):
    return page.locator(f"details[data-collapse-id='{section_id}']")


def reply(hub, page, slug, section_id, text, **fields):
    page.request.post(
        f"{hub.url}/api/reply", data={"doc": slug, "section_id": section_id, "text": text, **fields}
    )


def toggle_summary(page, section_id):
    was_open = details_of(page, section_id).evaluate("el => el.open")
    details_of(page, section_id).locator("summary").first.click(position=SUMMARY_CLICK_POSITION)
    page.wait_for_function(
        "([prefix, id, wasOpen]) => { const key = Object.keys(localStorage).find(k => k.startsWith(prefix)); const entry = key && JSON.parse(localStorage.getItem(key))[id]; return entry && entry.collapsed === wasOpen; }",
        arg=[COLLAPSE_KEY_PREFIX, section_id, was_open],
    )


def open_states(page, section_ids):
    return [details_of(page, section_id).evaluate("el => el.open") for section_id in section_ids]


def test_manually_collapsed_sections_stay_collapsed_after_reload_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    toggle_summary(page, ids[1])
    page.reload()
    page.wait_for_selector(DETAILS)

    assert open_states(page, ids) == [False, False, True, True]


def test_collapsed_state_is_stored_by_section_id_not_by_dom_hash_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    stored = json.loads(page.evaluate(f"localStorage.getItem('{COLLAPSE_KEY_PREFIX}{slug}')"))

    assert stored[ids[0]]["collapsed"] is True
    assert "hash" not in stored[ids[0]]


def test_collapsed_section_stays_collapsed_after_typing_in_another_section_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    page.locator(f"textarea[data-compose-for='{ids[1]}']").fill("typing elsewhere")
    page.reload()
    page.wait_for_selector(DETAILS)

    assert open_states(page, ids)[0] is False


def test_new_reply_marks_collapsed_section_updated_without_opening_it_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.locator(UPDATED_DOT).first.wait_for(timeout=WAIT_MS)

    assert open_states(page, ids)[0] is False
    page.reload()
    page.wait_for_selector(DETAILS)
    assert page.locator(UPDATED_DOT).count() == 1
    assert open_states(page, ids)[0] is False


def test_opening_an_updated_section_clears_its_dot_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.locator(UPDATED_DOT).first.wait_for(timeout=WAIT_MS)
    toggle_summary(page, ids[0])
    page.reload()
    page.wait_for_selector(DETAILS)

    assert page.locator(UPDATED_DOT).count() == 0
    assert open_states(page, ids)[0] is True


def test_auto_open_on_new_reply_opens_collapsed_section_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    page.locator(AUTO_OPEN).check()
    assert page.evaluate(f"localStorage.getItem('{AUTO_OPEN_KEY}')") == "true"
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.wait_for_function(
        "id => document.querySelector(`details[data-collapse-id='${id}']`).open", arg=ids[0], timeout=WAIT_MS
    )


def test_collapse_all_then_expand_all_each_take_one_click_adr_none(hub, page, thread):
    slug, ids = thread
    page.locator(COLLAPSE_ALL).click()
    assert open_states(page, ids) == [False] * len(ids)
    page.reload()
    page.wait_for_selector(DETAILS)
    assert open_states(page, ids) == [False] * len(ids)
    page.locator(EXPAND_ALL).click()
    assert open_states(page, ids) == [True] * len(ids)


def test_collapse_all_keeps_the_updated_dot_after_reload_adr_none(hub, page, thread):
    slug, ids = thread
    toggle_summary(page, ids[0])
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.locator(UPDATED_DOT).first.wait_for(timeout=WAIT_MS)
    page.locator(COLLAPSE_ALL).click()
    page.reload()
    page.wait_for_selector(DETAILS)

    assert page.locator(UPDATED_DOT).count() == 1


def test_state_saved_before_seen_existed_counts_as_seen_adr_none(hub, page, thread):
    slug, ids = thread
    legacy = {ids[0]: {"collapsed": True, "hash": "legacy"}}
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [COLLAPSE_KEY_PREFIX + slug, json.dumps(legacy)])
    page.reload()
    page.wait_for_selector(DETAILS)

    assert open_states(page, ids)[0] is False
    assert page.locator(UPDATED_DOT).count() == 0


@pytest.mark.parametrize("raw", CORRUPT_STORAGE_VALUES)
@pytest.mark.parametrize("key_prefix", [COLLAPSE_KEY_PREFIX, REPLY_FOLD_KEY_PREFIX, AUTO_OPEN_KEY])
def test_corrupt_storage_still_renders_every_section_adr_none(hub, page, thread, key_prefix, raw):
    slug, ids = thread
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.wait_for_selector(f"text={REPLY_TEXT}", timeout=WAIT_MS)
    key = key_prefix if key_prefix == AUTO_OPEN_KEY else key_prefix + slug
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [key, raw])
    page.reload()
    page.wait_for_selector(DETAILS)
    page.wait_for_selector(f"text={REPLY_TEXT}")

    assert page.locator(DETAILS).count() == len(ids) + DEFAULT_SECTION_COUNT


def test_toc_click_names_the_clicked_section_when_everything_is_collapsed_adr_none(hub, page, thread):
    slug, ids = thread
    page.locator(COLLAPSE_ALL).click()
    for section_id in ids:
        title = page.locator(f"{TOC_LINKS}[data-toc-id='{section_id}']").inner_text().split("\n")[0]
        page.locator(f"{TOC_LINKS}[data-toc-id='{section_id}']").click()
        page.wait_for_function(
            "([selector, title]) => document.querySelector(selector).textContent === title", arg=[BAR_SECTION, title]
        )
        current = page.locator("#toc a[aria-current='location']").get_attribute("data-toc-id")
        assert current == section_id


def test_reply_can_be_folded_and_stays_folded_after_reload_adr_none(hub, page, thread):
    slug, ids = thread
    reply(hub, page, slug, ids[0], REPLY_TEXT)
    page.wait_for_selector(f"text={REPLY_TEXT}", timeout=WAIT_MS)
    toggle = page.locator(f"{BUBBLE}:has-text('{REPLY_TEXT}') {FOLD_TOGGLE}")
    toggle.click()
    assert not page.get_by_text(REPLY_TEXT).is_visible()
    page.reload()
    page.wait_for_selector(DETAILS)

    assert not page.get_by_text(REPLY_TEXT).is_visible()
    page.locator(f"{BUBBLE}:has-text('{REPLY_TEXT}') {FOLD_TOGGLE}").click()
    assert page.get_by_text(REPLY_TEXT).is_visible()


def test_controls_work_from_keyboard_with_visible_focus_adr_none(hub, page, thread):
    slug, ids = thread
    page.locator(COLLAPSE_ALL).focus()
    page.keyboard.press("Enter")
    assert open_states(page, ids) == [False] * len(ids)
    page.locator(EXPAND_ALL).focus()
    page.keyboard.press("Space")
    assert open_states(page, ids) == [True] * len(ids)
    focused_top = page.evaluate("document.activeElement.getBoundingClientRect().top")
    bars_bottom = page.evaluate(
        "ids => Math.max(...ids.map(i => { const e = document.getElementById(i); return e.classList.contains('hidden') ? 0 : e.getBoundingClientRect().bottom; }))",
        STICKY_BAR_IDS,
    )
    assert focused_top >= bars_bottom - STICKY_TOLERANCE_PX


CLICK_AND_RERENDER_SCRIPT = """
([id, marker]) => {
  const details = document.querySelector(`details[data-collapse-id="${id}"]`);
  details.querySelector("summary").click();
  const next = JSON.parse(JSON.stringify(lastState));
  const section = next.sections.find(s => s.id === id);
  section.html = (section.html || "") + marker;
  lastState = next;
  render(next);
  return document.querySelector(`details[data-collapse-id="${id}"]`).open;
}
"""
RERENDER_MARKER = "<p>rerender marker</p>"


def stored_collapsed(page, slug, section_id):
    return json.loads(page.evaluate(f"localStorage.getItem('{COLLAPSE_KEY_PREFIX}{slug}')"))[section_id]["collapsed"]


@pytest.mark.parametrize("start_open", [True, False])
def test_toggle_clicked_in_the_same_task_as_a_rerender_is_kept_adr_none(hub, page, thread, start_open):
    slug, ids = thread
    if not start_open:
        toggle_summary(page, ids[0])
    open_after_rerender = page.evaluate(CLICK_AND_RERENDER_SCRIPT, [ids[0], RERENDER_MARKER])
    page.wait_for_selector("text=rerender marker", state="attached")
    page.wait_for_timeout(100)

    assert open_after_rerender is (not start_open)
    assert details_of(page, ids[0]).evaluate("el => el.open") is (not start_open)
    assert stored_collapsed(page, slug, ids[0]) is start_open
    page.reload()
    page.wait_for_selector(DETAILS)
    assert details_of(page, ids[0]).evaluate("el => el.open") is (not start_open)
