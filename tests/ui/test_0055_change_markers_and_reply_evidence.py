"""ADR 0055 (builds on 0048, 0050): change marker on a rewritten section and
evidence under a reply, in the real page."""

import json
import re

import pytest

from interactive_docs import storage

pytestmark = pytest.mark.ui

WAIT_MS = 15000
MIN_HIT_PX = 24
SECTION_TITLE = "Plan"
OTHER_TITLE = "Other"
FIRST_HTML = "<p>alpha beta gamma</p>"
SECOND_HTML = "<p>alpha delta gamma</p>"
THIRD_HTML = "<p>alpha delta omega</p>"
REMOVED_WORD = "beta"
ADDED_WORD = "delta"
VIEWED_KEY_PREFIX = "interactive-doc-change-viewed:"
CORRUPT_STORAGE_VALUES = ["42", "true", "null", "[1, 2]", '"text"', "{not json"]
NOTHING_VIEWED = "{}"
HOSTILE_HTML = "<p>x</p><script>window.evidenceExecuted=true</script><img src=x onerror=window.evidenceExecuted=true>"
EVIDENCE_URL = "https://example.com/source"
HOSTILE_URL = "javascript:window.evidenceExecuted=true"
HOSTILE_QUOTE = "<img src=x onerror=window.evidenceExecuted=true>quoted"
REPLY_TEXT = "The value is 42."
UNKNOWN_SECTION = "no-such-section"
MARKER = "[data-change-marker]"
DIFF = "[data-change-diff]"
TOC_MARKER = "#toc [data-toc-change-marker]"
EVIDENCE = ".reply-evidence"
NARROW_PAGE_WIDTH = 375
MEDIUM_PAGE_WIDTH = 768
LONG_WORD_LENGTH = 120
LONG_WORD = "w" * LONG_WORD_LENGTH
PAGE_HEIGHT = 800
SUMMARY_CLICK_POSITION = {"x": 600, "y": 10}
MIN_SECTIONS_ON_PAGE = 3
WRONG_TYPED_VIEWED_VALUE = 7
MIN_TEXT_CONTRAST = 4.5
TOC_OPTION_SUFFIX = "(updated)"
PARAGRAPHS_OLD = "<p>alpha</p><p>keep</p>"
PARAGRAPHS_NEW = "<p>alpha2</p><p>keep</p>"
PARAGRAPH_REMOVED = "alpha"
PARAGRAPH_ADDED = "alpha2"
SRGB_CHANNEL_MAX = 255
SRGB_LINEAR_CUTOFF = 0.03928
SRGB_LINEAR_DIVISOR = 12.92
SRGB_GAMMA_OFFSET = 0.055
SRGB_GAMMA_SCALE = 1.055
SRGB_GAMMA_EXPONENT = 2.4
LUMINANCE_WEIGHTS = (0.2126, 0.7152, 0.0722)
CONTRAST_FLARE = 0.05
WHITE_RGB = [255, 255, 255]
RGB_CHANNEL_COUNT = 3
ALPHA_INDEX = 3
FULLY_TRANSPARENT = 0
NON_WORD_CHARACTERS = re.compile(r"[^a-z0-9]", re.IGNORECASE)
SEND_BUTTON_TEXT = "Send"
MALFORMED_EVIDENCE = "not a list"


@pytest.fixture
def doc(hub, page):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Changes"}).json()["slug"]
    section_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": SECTION_TITLE}).json()["id"]
    other_id = page.request.post(f"{hub.url}/api/section", data={"doc": slug, "title": OTHER_TITLE}).json()["id"]
    return slug, section_id, other_id


def rewrite(hub, page, slug, section_id, html):
    response = page.request.put(f"{hub.url}/api/section/html", data={"doc": slug, "section_id": section_id, "html": html})
    assert response.ok, response.text()


def rewrite_twice(hub, page, slug, section_id):
    rewrite(hub, page, slug, section_id, FIRST_HTML)
    rewrite(hub, page, slug, section_id, SECOND_HTML)


def open_doc(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector("details[data-collapse-id]")


def marker_of(page, section_id):
    return page.locator(f"[data-change-marker='{section_id}']")


def reply(hub, page, slug, section_id, **fields):
    response = page.request.post(
        f"{hub.url}/api/reply", data={"doc": slug, "section_id": section_id, "text": REPLY_TEXT, **fields}
    )
    assert response.ok, response.text()


def test_rewritten_section_shows_updated_marker_in_title_and_contents_adr_0055(hub, page, doc):
    slug, section_id, other_id = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)

    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    assert marker_of(page, section_id).inner_text().startswith("updated")
    assert page.locator(f"#toc a[data-toc-id='{section_id}'] [data-toc-change-marker]").count() == 1
    assert marker_of(page, other_id).count() == 0
    assert page.locator(f"#toc a[data-toc-id='{other_id}'] [data-toc-change-marker]").count() == 0


def test_one_click_shows_diff_and_clears_marker_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    marker_of(page, section_id).click()

    diff = page.locator(f"{DIFF} .diff-view")
    assert NON_WORD_CHARACTERS.sub("", diff.locator("del").text_content()) == REMOVED_WORD
    assert NON_WORD_CHARACTERS.sub("", diff.locator("ins").text_content()) == ADDED_WORD
    assert page.locator(MARKER).count() == 0
    assert page.locator(TOC_MARKER).count() == 0


def test_marker_survives_reload_until_viewed_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    page.reload()
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)
    marker_of(page, section_id).click()
    page.reload()
    page.wait_for_selector("details[data-collapse-id]")
    page.locator(f"#toc a[data-toc-id='{section_id}']").wait_for(timeout=WAIT_MS)

    assert page.locator(MARKER).count() == 0
    assert page.locator(DIFF).count() == 0


def test_another_rewrite_after_viewing_brings_the_marker_back_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)
    marker_of(page, section_id).click()

    rewrite(hub, page, slug, section_id, THIRD_HTML)

    marker_of(page, section_id).wait_for(timeout=WAIT_MS)


def test_first_visit_takes_existing_rewrites_as_viewed_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    rewrite_twice(hub, page, slug, section_id)

    open_doc(hub, page, slug)
    page.locator(f"#toc a[data-toc-id='{section_id}']").wait_for(timeout=WAIT_MS)

    assert page.locator(MARKER).count() == 0


def test_closing_the_diff_hides_it_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)
    marker_of(page, section_id).click()

    page.locator(".change-diff-close").click()

    page.locator(DIFF).wait_for(state="detached", timeout=WAIT_MS)
    assert page.locator(DIFF).count() == 0


def test_marker_on_a_collapsed_section_opens_it_and_shows_the_diff_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    details = page.locator(f"details[data-collapse-id='{section_id}']")
    details.locator("summary").first.click(position=SUMMARY_CLICK_POSITION)
    assert details.evaluate("el => el.open") is False
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    marker_of(page, section_id).click()

    assert details.evaluate("el => el.open") is True
    assert page.locator(DIFF).is_visible()


def test_marker_works_from_the_keyboard_and_has_a_large_hit_area_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)
    box = marker_of(page, section_id).bounding_box()

    marker_of(page, section_id).focus()
    page.keyboard.press("Enter")

    assert box["height"] >= MIN_HIT_PX and box["width"] >= MIN_HIT_PX
    assert page.locator(DIFF).is_visible()
    assert page.evaluate("document.activeElement.classList.contains('change-diff-close')")


def test_diff_of_hostile_html_stays_inert_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    rewrite(hub, page, slug, section_id, HOSTILE_HTML)
    rewrite(hub, page, slug, section_id, SECOND_HTML)
    open_doc(hub, page, slug)
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [VIEWED_KEY_PREFIX + slug, NOTHING_VIEWED])
    page.reload()
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    marker_of(page, section_id).click()

    assert page.evaluate("window.evidenceExecuted") is None
    assert page.locator(f"{DIFF} script, {DIFF} img").count() == 0
    assert "alpha" in page.locator(DIFF).inner_text() and "[script removed" in page.locator(DIFF).inner_text()


@pytest.mark.parametrize("stored", CORRUPT_STORAGE_VALUES)
def test_corrupt_viewed_storage_never_breaks_the_page_adr_0055(hub, page, doc, stored):
    slug, section_id, _ = doc
    rewrite_twice(hub, page, slug, section_id)
    open_doc(hub, page, slug)
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [VIEWED_KEY_PREFIX + slug, stored])

    page.reload()
    page.wait_for_selector("details[data-collapse-id]")
    page.locator(f"#toc a[data-toc-id='{section_id}']").wait_for(timeout=WAIT_MS)

    assert page.locator("article[data-section-id]").count() >= MIN_SECTIONS_ON_PAGE
    assert page.locator(MARKER).count() == 0


def test_viewed_map_with_wrong_value_types_is_ignored_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    rewrite_twice(hub, page, slug, section_id)
    open_doc(hub, page, slug)
    page.evaluate("([key, value]) => localStorage.setItem(key, value)", [VIEWED_KEY_PREFIX + slug, json.dumps({section_id: WRONG_TYPED_VIEWED_VALUE})])

    page.reload()

    marker_of(page, section_id).wait_for(timeout=WAIT_MS)


def narrow_page(browser, width):
    return browser.new_context(viewport={"width": width, "height": PAGE_HEIGHT}).new_page()


def test_marker_fits_a_narrow_screen_adr_0055(hub, browser, doc):
    slug, section_id, _ = doc
    page = narrow_page(browser, NARROW_PAGE_WIDTH)
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    box = marker_of(page, section_id).bounding_box()
    page.context.close()

    assert box["x"] >= 0 and box["x"] + box["width"] <= NARROW_PAGE_WIDTH


def test_contents_dropdown_marks_changed_section_below_xl_adr_0055(hub, browser, doc):
    slug, section_id, other_id = doc
    page = narrow_page(browser, MEDIUM_PAGE_WIDTH)
    open_doc(hub, page, slug)
    rewrite_twice(hub, page, slug, section_id)

    page.wait_for_function(
        "([id, suffix]) => document.querySelector(`#toc-select option[value='${id}']`).textContent.includes(suffix)",
        arg=[section_id, TOC_OPTION_SUFFIX],
        timeout=WAIT_MS,
    )
    other_text = page.locator(f"#toc-select option[value='{other_id}']").text_content()
    page.context.close()

    assert TOC_OPTION_SUFFIX not in other_text


def test_diff_keeps_paragraphs_apart_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    open_doc(hub, page, slug)
    rewrite(hub, page, slug, section_id, PARAGRAPHS_OLD)
    rewrite(hub, page, slug, section_id, PARAGRAPHS_NEW)
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)

    marker_of(page, section_id).click()

    diff = page.locator(f"{DIFF} .diff-view")
    assert NON_WORD_CHARACTERS.sub("", diff.locator("del").text_content()) == PARAGRAPH_REMOVED
    assert NON_WORD_CHARACTERS.sub("", diff.locator("ins").text_content()) == PARAGRAPH_ADDED


VISIBLE_IN_SCROLL_ROW = """el => {
    const row = el.closest('.overflow-x-auto');
    const box = el.getBoundingClientRect();
    const clip = row.getBoundingClientRect();
    return { left: box.left - clip.left, right: clip.right - box.right };
}"""


def open_narrow_diff(hub, browser, doc):
    slug, section_id, _ = doc
    page = narrow_page(browser, NARROW_PAGE_WIDTH)
    open_doc(hub, page, slug)
    rewrite(hub, page, slug, section_id, f"<p>{LONG_WORD} alpha</p>")
    rewrite(hub, page, slug, section_id, f"<p>{LONG_WORD} beta</p>")
    marker_of(page, section_id).wait_for(timeout=WAIT_MS)
    marker_of(page, section_id).click()
    page.locator(".change-diff-close").wait_for(timeout=WAIT_MS)
    return page


def test_close_changes_button_is_fully_visible_in_its_scroll_row_on_a_narrow_screen_adr_0055(hub, browser, doc):
    page = open_narrow_diff(hub, browser, doc)

    room = page.locator(".change-diff-close").evaluate(VISIBLE_IN_SCROLL_ROW)
    page.context.close()

    assert room["left"] >= 0 and room["right"] >= 0


def test_send_button_is_fully_visible_in_its_scroll_row_on_a_narrow_screen_adr_0055(hub, browser, doc):
    page = open_narrow_diff(hub, browser, doc)

    room = page.get_by_role("button", name=SEND_BUTTON_TEXT, exact=True).first.evaluate(VISIBLE_IN_SCROLL_ROW)
    page.context.close()

    assert room["left"] >= 0 and room["right"] >= 0


def channel_luminance(value):
    unit = value / SRGB_CHANNEL_MAX
    if unit <= SRGB_LINEAR_CUTOFF:
        return unit / SRGB_LINEAR_DIVISOR
    return ((unit + SRGB_GAMMA_OFFSET) / SRGB_GAMMA_SCALE) ** SRGB_GAMMA_EXPONENT


def luminance(rgb):
    return sum(weight * channel_luminance(channel) for weight, channel in zip(LUMINANCE_WEIGHTS, rgb))


def contrast_ratio(foreground, background):
    lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lighter + CONTRAST_FLARE) / (darker + CONTRAST_FLARE)


EFFECTIVE_COLOURS = """(el, { white, channels, alphaIndex, transparent }) => {
    const parse = value => value.match(/[\\d.]+/g).map(Number);
    let node = el;
    let background = white;
    while (node) {
        const parsed = parse(getComputedStyle(node).backgroundColor);
        if (parsed.length <= alphaIndex || parsed[alphaIndex] > transparent) { background = parsed.slice(0, channels); break; }
        node = node.parentElement;
    }
    return { foreground: parse(getComputedStyle(el).color).slice(0, channels), background };
}"""


def test_inert_evidence_text_has_aa_contrast_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    reply(hub, page, slug, section_id, evidence=[{"url": HOSTILE_URL}])
    open_doc(hub, page, slug)
    page.wait_for_selector("[data-evidence-inert]")

    colours = page.locator("[data-evidence-inert]").first.evaluate(
        EFFECTIVE_COLOURS,
        {"white": WHITE_RGB, "channels": RGB_CHANNEL_COUNT, "alphaIndex": ALPHA_INDEX, "transparent": FULLY_TRANSPARENT},
    )

    assert contrast_ratio(colours["foreground"], colours["background"]) >= MIN_TEXT_CONTRAST


def test_reply_without_evidence_shows_no_evidence_block_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    reply(hub, page, slug, section_id)
    open_doc(hub, page, slug)
    page.wait_for_selector(".reply-body")

    assert page.locator(EVIDENCE).count() == 0


def test_reply_evidence_renders_link_section_link_and_quote_adr_0055(hub, page, doc):
    slug, section_id, other_id = doc
    reply(
        hub, page, slug, section_id,
        evidence=[{"url": EVIDENCE_URL, "quote": "the source says so"}, {"section_id": other_id}],
    )
    open_doc(hub, page, slug)
    page.wait_for_selector(EVIDENCE)

    link = page.locator(".evidence-url-link")

    assert link.get_attribute("href") == EVIDENCE_URL
    assert link.get_attribute("target") == "_blank"
    assert "noopener" in link.get_attribute("rel")
    assert page.locator(".evidence-quote").inner_text() == "the source says so"
    assert page.locator(".evidence-section-link").inner_text() == OTHER_TITLE


def test_section_evidence_link_opens_that_section_inside_the_app_adr_0055(hub, page, doc):
    slug, section_id, other_id = doc
    reply(hub, page, slug, section_id, evidence=[{"section_id": other_id}])
    open_doc(hub, page, slug)
    other = page.locator(f"details[data-collapse-id='{other_id}']")
    other.locator("summary").first.click(position=SUMMARY_CLICK_POSITION)
    assert other.evaluate("el => el.open") is False
    url_before = page.url

    page.locator(".evidence-section-link").click()

    page.wait_for_function("id => document.querySelector(`details[data-collapse-id='${id}']`).open", arg=other_id)
    assert page.url == url_before


def test_hostile_evidence_stays_inert_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    reply(
        hub, page, slug, section_id,
        evidence=[{"url": HOSTILE_URL, "quote": HOSTILE_QUOTE}, {"section_id": UNKNOWN_SECTION}],
    )
    open_doc(hub, page, slug)
    page.wait_for_selector(EVIDENCE)

    assert page.locator(f"{EVIDENCE} a").count() == 0
    assert page.locator(f"{EVIDENCE} img").count() == 0
    assert page.locator("[data-evidence-inert]").count() == 2
    assert page.evaluate("window.evidenceExecuted") is None
    assert HOSTILE_URL in page.locator(EVIDENCE).inner_text()


def test_malformed_evidence_in_state_never_breaks_the_thread_adr_0055(hub, page, doc):
    slug, section_id, _ = doc
    reply(hub, page, slug, section_id)
    path = storage.state_file(slug)
    raw = json.loads(path.read_text())
    target = next(section for section in raw["sections"] if section["id"] == section_id)
    target["replies"][0]["evidence"] = MALFORMED_EVIDENCE
    path.write_text(json.dumps(raw))

    open_doc(hub, page, slug)
    page.wait_for_selector(".reply-body")

    assert page.locator(EVIDENCE).count() == 0
