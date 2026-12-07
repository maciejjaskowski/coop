import pytest
from fastapi.testclient import TestClient
from seeding import seed_doc

from interactive_docs.app import app

pytestmark = pytest.mark.ui

THREAD_TITLE = "Tab Walk Check"
SHARED_NOTE_TEXT = "# Notes\n\nDecide the rollout plan\n\nMore detail below."
SECTION_TITLES = ["Pricing", "Rollout", "Risks", "Costs"]
FILLER_PARAGRAPHS = 20
SECTION_BODY_HTML = "<p>filler</p>" * FILLER_PARAGRAPHS
VIEWPORTS = [(375, 800), (768, 800), (1280, 720)]
MAX_TAB_STOPS = 120
SETTLE_MS = 50
STICKY_BARS = ["#thread-bar", "#pinned-note"]
ACTION_BUTTON_ID = "looks-good"
ADD_COLUMN_LEFT_ID = "add-column-left"
ADD_COLUMN_RIGHT_ID = "add-column-right"
LABEL_MAX_CHARS = 40
WALK_KEYS = ["Tab", "Shift+Tab"]

FOCUSED_COVERAGE_JS = """([bars, labelMaxChars]) => {
  const el = document.activeElement;
  const r = el.getBoundingClientRect();
  const barElements = bars.map(sel => document.querySelector(sel)).filter(bar => bar && !bar.classList.contains('hidden'));
  const insideBar = barElements.some(bar => bar.contains(el));
  const under = barElements.map(bar => bar.getBoundingClientRect())
    .some(b => b.bottom > r.top && b.top < r.bottom && b.right > r.left && b.left < r.right);
  const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  const label = el.id || el.getAttribute('data-action-id') || el.textContent.trim().slice(0, labelMaxChars);
  const measurable = el !== document.body && r.width > 0 && r.height > 0;
  return {label, insideBar, measurable, covered: measurable && !insideBar && (under || !hit || !(el.contains(hit) || hit.contains(el)))};
}"""


@pytest.fixture
def api(hub):
    return TestClient(app)


@pytest.fixture
def slug(api):
    created = seed_doc(THREAD_TITLE, SECTION_TITLES, lambda _title: SECTION_BODY_HTML)
    api.put("/api/shared-note", json={"doc": created, "text": SHARED_NOTE_TEXT})
    return created


def tab_walk(page, key):
    page.evaluate("() => document.activeElement && document.activeElement.blur()")
    stops = []
    for _ in range(MAX_TAB_STOPS):
        page.keyboard.press(key)
        page.wait_for_timeout(SETTLE_MS)
        stops.append(page.evaluate(FOCUSED_COVERAGE_JS, [STICKY_BARS, LABEL_MAX_CHARS]))
    return stops


@pytest.mark.parametrize("key", WALK_KEYS)
@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_no_focused_control_sits_under_a_sticky_bar_adr_none(browser, hub, slug, width, height, key):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(".section-wrap")
    try:
        stops = tab_walk(page, key)
    finally:
        page.close()
    labels = {stop["label"] for stop in stops}
    assert {ACTION_BUTTON_ID, ADD_COLUMN_LEFT_ID, ADD_COLUMN_RIGHT_ID} <= labels
    assert any(stop["insideBar"] for stop in stops)
    assert [stop["label"] for stop in stops if stop["covered"]] == []
