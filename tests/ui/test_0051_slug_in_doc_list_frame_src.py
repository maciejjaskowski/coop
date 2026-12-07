"""ADR 0051: the doc list builds the frame src from the encoded slug, and the add-thread prompt shows the group as text."""

import json
import re

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
HOSTILE_SLUG = "a b/c?x=1#y"
ENCODED_SLUG = "a%20b%2Fc%3Fx%3D1%23y"
EXPECTED_FRAME_SRC = f"/{ENCODED_SLUG}/doc.html"
FRAME_SELECTOR = "#doc-frame"
THREAD_LINK = ".thread-link"
PROMPT_GROUP = "ops-team"
ADD_THREAD_BUTTON = ".add-thread-in-group"
DOC_STUB = {"slug": HOSTILE_SLUG, "title": "Hostile slug", "group": None, "archived": False}
HTML_CONTENT_TYPE = "text/html"


def serve_hostile_slug_list(page):
    def fulfil_docs(route):
        route.fulfill(content_type="application/json", body=json.dumps([DOC_STUB]))

    page.route(re.compile(r"/api/docs$"), fulfil_docs)
    page.route(re.compile(r"/doc\.html$"), lambda route: route.fulfill(content_type=HTML_CONTENT_TYPE, body=""))


def test_frame_src_uses_the_encoded_slug(hub, page):
    serve_hostile_slug_list(page)
    page.goto(f"{hub.url}/")
    page.wait_for_selector(THREAD_LINK, timeout=RENDER_TIMEOUT_MS)
    page.click(THREAD_LINK)
    assert page.get_attribute(FRAME_SELECTOR, "src") == EXPECTED_FRAME_SRC


def test_add_thread_prompt_shows_the_group_as_text(hub, page):
    page.request.post(f"{hub.url}/api/groups", data={"group": PROMPT_GROUP})
    page.goto(f"{hub.url}/")
    page.wait_for_selector(ADD_THREAD_BUTTON, timeout=RENDER_TIMEOUT_MS)
    messages = []

    def dismiss(dialog):
        messages.append(dialog.message)
        dialog.dismiss()

    page.on("dialog", dismiss)
    page.click(ADD_THREAD_BUTTON)
    assert messages == [f'New thread title in "{PROMPT_GROUP}":']
