"""ADR 0051: group names and listener agent ids in the doc list are shown as text, in a real browser."""

import json

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 500
IMG_FLAG = "__pwn_group_img"
SVG_FLAG = "__pwn_agent_svg"
SCRIPT_FLAG = "__pwn_agent_script"
FLAGS = [IMG_FLAG, SVG_FLAG, SCRIPT_FLAG]
BROKEN_IMAGE = "data:image/png;base64,broken"
HOSTILE_GROUP = f'<img src="{BROKEN_IMAGE}" onerror="window.{IMG_FLAG}=1">"><b>group</b>'
HOSTILE_AGENT_IDS = [
    f'<svg onload="window.{SVG_FLAG}=1"></svg>',
    f'"><script>window.{SCRIPT_FLAG}=1</script>',
]
DOC_SLUG = "stubbed-doc"
DOC_TITLE = "Stubbed doc"
JSON_CONTENT_TYPE = "application/json"
LIST_CARD = f'[data-thread-card="{DOC_SLUG}"]'
GROUP_HEADING = "#list h2"
ADD_THREAD_BUTTON = ".add-thread-in-group"
LISTENER = f"{LIST_CARD} .doc-listener"
CLEAR_BUTTON_LABEL = "×"
INJECTED_ELEMENTS = "#list img, #list svg, #list script, #list b, #list [onerror], #list [onload]"
AGENT_ATTRIBUTES = "els => els.map(e => e.dataset.agent)"


def stub_doc_list(page):
    doc = {
        "slug": DOC_SLUG,
        "title": DOC_TITLE,
        "group": HOSTILE_GROUP,
        "listeners": [{"agent_id": agent_id} for agent_id in HOSTILE_AGENT_IDS],
    }
    page.route("**/api/docs", lambda route: route.fulfill(body=json.dumps([doc]), content_type=JSON_CONTENT_TYPE))
    page.route(
        "**/api/groups", lambda route: route.fulfill(body=json.dumps([HOSTILE_GROUP]), content_type=JSON_CONTENT_TYPE)
    )


def test_doc_list_shows_hostile_group_and_agent_id_as_text(hub, page):
    stub_doc_list(page)
    page.goto(f"{hub.url}/")
    page.wait_for_selector(LIST_CARD, timeout=RENDER_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag
    assert page.locator(INJECTED_ELEMENTS).count() == 0
    assert page.locator(GROUP_HEADING).all_text_contents() == [HOSTILE_GROUP]
    assert page.locator(ADD_THREAD_BUTTON).get_attribute("data-group") == HOSTILE_GROUP
    assert sorted(page.locator(LISTENER).evaluate_all(AGENT_ATTRIBUTES)) == sorted(HOSTILE_AGENT_IDS)
    shown = [text.replace(CLEAR_BUTTON_LABEL, "").strip() for text in page.locator(LISTENER).all_text_contents()]
    assert sorted(shown) == sorted(HOSTILE_AGENT_IDS)
