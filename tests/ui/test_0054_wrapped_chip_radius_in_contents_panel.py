"""ADR 0054 (full i18n message catalog): a wrapped chip in the contents panel is a rounded rectangle, a one-line chip stays a pill."""

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.ui

RENDER_TIMEOUT_MS = 5000
WRAPPING_TAG = "wrapping-chip-label-" * 10
SHORT_TAG = "short"
PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1440
WIDTHS = [PHONE_WIDTH, TABLET_WIDTH, DESKTOP_WIDTH]
VIEWPORT_HEIGHT = 900
CHIP = "#toc [data-toc-tag-chip]"
SCREENSHOT_DIR = Path(__file__).resolve().parents[2] / "tasks" / "done" / "soften-wrapped-chip-radius-in-contents-panel" / "screenshots"
METRICS_SCRIPT = """el => {
  const style = getComputedStyle(el);
  return {
    radius: parseFloat(style.borderTopLeftRadius),
    lineHeight: parseFloat(style.lineHeight) || parseFloat(style.fontSize) * 1.2,
    height: el.getBoundingClientRect().height,
  };
}"""


def open_doc_with_tags(hub, tmp_path, page, tags):
    slug = page.request.post(f"{hub.url}/api/docs", data={"title": "Chips"}).json()["slug"]
    state_file = tmp_path / slug / "state.json"
    state = json.loads(state_file.read_text())
    state["sections"][0]["tags"] = tags
    state_file.write_text(json.dumps(state))
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.locator(CHIP).first.wait_for(state="attached", timeout=RENDER_TIMEOUT_MS)


@pytest.mark.parametrize("width", WIDTHS)
def test_wrapped_chip_is_a_rounded_rectangle_adr_0054(hub, tmp_path, page, width):
    page.set_viewport_size({"width": width, "height": VIEWPORT_HEIGHT})
    open_doc_with_tags(hub, tmp_path, page, [WRAPPING_TAG, SHORT_TAG])
    wrapped = page.locator(CHIP).first.evaluate(METRICS_SCRIPT)
    short = page.locator(CHIP).last.evaluate(METRICS_SCRIPT)
    assert wrapped["radius"] <= wrapped["lineHeight"] / 2
    assert short["radius"] >= short["height"] / 2
    if width >= DESKTOP_WIDTH:
        assert wrapped["height"] > wrapped["lineHeight"] * 2
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SCREENSHOT_DIR / f"wrapped-chip-{width}.png"))
