"""ADR 0051: section tab titles and section/tab ids are inert text and data, in a real browser."""

import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 500
IMG_FLAG = "__pwn_tab_img"
SVG_FLAG = "__pwn_tab_svg"
BREAKOUT_FLAG = "__pwn_tab_breakout"
SECTION_ID_FLAG = "__pwn_section_id"
TAB_ID_FLAG = "__pwn_tab_id"
TOC_FLAG = "__pwn_toc_id"
FLAGS = [IMG_FLAG, SVG_FLAG, BREAKOUT_FLAG, SECTION_ID_FLAG, TAB_ID_FLAG, TOC_FLAG]
BROKEN_IMAGE = "data:image/png;base64,broken"
HOSTILE_TITLES = [
    f'<img src="{BROKEN_IMAGE}" onerror="window.{IMG_FLAG}=1">',
    f'<svg onload="window.{SVG_FLAG}=1"></svg>',
    f"');window.{BREAKOUT_FLAG}=1;//",
]
PLAIN_TITLE = 'Tom & "Jerry" it\'s <b>fine</b>'
HOSTILE_SECTION_ID = f"s');window.{SECTION_ID_FLAG}=1;//\"><img src={BROKEN_IMAGE} onerror=\"window.{SECTION_ID_FLAG}=2"
HOSTILE_TAB_IDS = [
    f"t');window.{TAB_ID_FLAG}=1;//",
    f'"><img src={BROKEN_IMAGE} onerror="window.{TAB_ID_FLAG}=2',
    "t3",
    "t4",
]
TAB_TITLES = [*HOSTILE_TITLES, PLAIN_TITLE]
TAB_BUTTONS = "#columns button[data-tab-id]"
TOC_LINK = "[data-toc-id]"
ACTIVE_TAB_CLASS = "border-indigo-600"
PANE_TEXT = "pane-{index}"
NEW_ACTION_BUTTON = "button:has-text('+ new action')"
ACTION_TEXT_FIELD = "form[id^='action-form-'] textarea[name=text]"
COMMENT_FIELD = "textarea[data-compose-for]"
HISTORY_TOGGLE = "details[data-history-for] summary"
HISTORY_PICK = "details[data-history-for] input[type=checkbox]"
TYPED_TEXT = "typed text"
HISTORY_ENTRIES = [
    {"html": "<p>first</p>", "ts": "2026-12-01T09:00:00Z", "author": "agent-alpha"},
    {"html": "<p>second</p>", "ts": "2026-12-02T10:30:00Z", "author": "agent-beta"},
]
ACTION_PREVIEW = "[id^='action-preview-']"
INJECTED_ELEMENTS = "#columns img, #columns svg, #columns [onerror], #columns [onload], #columns b"


def seed_tabs(hub, tmp_path, page, tab_ids, tab_titles, section_id=None, history=None):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Tabs"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    section = state["sections"][0]
    if section_id is not None:
        section["id"] = section_id
    section["tabs"] = [
        {"id": tab_id, "title": title, "html": f"<p>{PANE_TEXT.format(index=index)}</p>"}
        for index, (tab_id, title) in enumerate(zip(tab_ids, tab_titles))
    ]
    if history is not None:
        section["tabs"][0]["history"] = history
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(TAB_BUTTONS, timeout=RENDER_TIMEOUT_MS)
    return page


def assert_nothing_executed(page):
    page.wait_for_timeout(SETTLE_MS)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag


def test_hostile_tab_titles_are_shown_as_text(hub, tmp_path, page):
    seed_tabs(hub, tmp_path, page, HOSTILE_TAB_IDS, TAB_TITLES)
    assert_nothing_executed(page)
    assert page.locator(TAB_BUTTONS).all_inner_texts() == TAB_TITLES
    assert page.locator(f"{TAB_BUTTONS} img, {TAB_BUTTONS} svg, {TAB_BUTTONS} b").count() == 0


def test_hostile_tab_ids_switch_panes_without_running_script(hub, tmp_path, page):
    seed_tabs(hub, tmp_path, page, HOSTILE_TAB_IDS, TAB_TITLES)
    buttons = page.locator(TAB_BUTTONS)
    for index in range(buttons.count()):
        buttons.nth(index).click()
        page.wait_for_selector(f"text={PANE_TEXT.format(index=index)}", timeout=RENDER_TIMEOUT_MS)
        assert page.locator("text=/pane-\\d/").all_inner_texts() == [PANE_TEXT.format(index=index)]
    assert_nothing_executed(page)
    assert page.locator(INJECTED_ELEMENTS).count() == 0


def test_hostile_section_id_switches_tabs_without_running_script(hub, tmp_path, page):
    seed_tabs(hub, tmp_path, page, HOSTILE_TAB_IDS, TAB_TITLES, section_id=HOSTILE_SECTION_ID)
    page.locator(TAB_BUTTONS).nth(1).click()
    page.wait_for_selector(f"text={PANE_TEXT.format(index=1)}", timeout=RENDER_TIMEOUT_MS)
    page.locator(TOC_LINK).first.click()
    assert_nothing_executed(page)
    assert page.locator(INJECTED_ELEMENTS).count() == 0


def test_hostile_section_id_in_comment_action_and_history_controls(hub, tmp_path, page):
    seed_tabs(hub, tmp_path, page, HOSTILE_TAB_IDS, TAB_TITLES, section_id=HOSTILE_SECTION_ID, history=HISTORY_ENTRIES)
    page.locator(COMMENT_FIELD).first.fill(TYPED_TEXT)
    page.locator(NEW_ACTION_BUTTON).first.click()
    page.locator(ACTION_TEXT_FIELD).first.type(TYPED_TEXT)
    assert page.locator(ACTION_PREVIEW).first.inner_text() == TYPED_TEXT
    page.locator(HISTORY_TOGGLE).first.click()
    page.locator(HISTORY_PICK).first.check()
    assert_nothing_executed(page)
    assert page.locator(INJECTED_ELEMENTS).count() == 0


def test_normal_titles_render_as_before(hub, tmp_path, page):
    titles = ["Design", "Implementation", "Review"]
    seed_tabs(hub, tmp_path, page, ["design", "impl", "review"], titles)
    assert page.locator(TAB_BUTTONS).all_inner_texts() == titles
    page.locator(TAB_BUTTONS).nth(2).click()
    page.wait_for_selector(f"text={PANE_TEXT.format(index=2)}", timeout=RENDER_TIMEOUT_MS)
    assert ACTIVE_TAB_CLASS in page.locator(TAB_BUTTONS).nth(2).get_attribute("class")
