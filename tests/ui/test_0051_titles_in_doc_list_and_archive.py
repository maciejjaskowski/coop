"""ADR 0051: thread titles in the doc list and the archive are shown as text, in a real browser."""

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
SETTLE_MS = 500
IMG_FLAG = "__pwn_title_img"
SVG_FLAG = "__pwn_title_svg"
SCRIPT_FLAG = "__pwn_title_script"
FLAGS = [IMG_FLAG, SVG_FLAG, SCRIPT_FLAG]
BROKEN_IMAGE = "data:image/png;base64,broken"
HOSTILE_TITLES = [
    f'<img src="{BROKEN_IMAGE}" onerror="window.{IMG_FLAG}=1">',
    f'<svg onload="window.{SVG_FLAG}=1"></svg>',
    f"</title><script>window.{SCRIPT_FLAG}=1</script>",
]
PLAIN_TITLE = 'Tom & "Jerry" it\'s <b>fine</b> &amp; once'
LIST_CARD = "[data-thread-card]"
ARCHIVE_CARD = "#list > div"
INJECTED_ELEMENTS = "#list img, #list svg, #list script, #list b, #list [onerror], #list [onload]"
TITLE_SELECTOR = "span.font-semibold"


def create_docs(page, hub, titles):
    return [page.request.post(f"{hub.url}/api/docs", data={"title": title}).json()["slug"] for title in titles]


def archive_docs(page, hub, slugs):
    for slug in slugs:
        page.request.post(f"{hub.url}/api/docs/archive", data={"doc": slug, "archived": True})


def assert_titles_are_text(page, card_selector, titles):
    page.wait_for_selector(card_selector, timeout=RENDER_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    for flag in FLAGS:
        assert page.evaluate(f"window.{flag}") is None, flag
    assert page.locator(INJECTED_ELEMENTS).count() == 0
    shown = page.locator(f"{card_selector} {TITLE_SELECTOR}").all_inner_texts()
    assert sorted(shown) == sorted(titles)


def test_doc_list_shows_hostile_titles_as_text(hub, page):
    titles = [*HOSTILE_TITLES, PLAIN_TITLE]
    create_docs(page, hub, titles)
    page.goto(f"{hub.url}/")
    assert_titles_are_text(page, LIST_CARD, titles)


def test_archive_shows_hostile_titles_as_text(hub, page):
    titles = [*HOSTILE_TITLES, PLAIN_TITLE]
    archive_docs(page, hub, create_docs(page, hub, titles))
    page.goto(f"{hub.url}/archive")
    assert_titles_are_text(page, ARCHIVE_CARD, titles)
