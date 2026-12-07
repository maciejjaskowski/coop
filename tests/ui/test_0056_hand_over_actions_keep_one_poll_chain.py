"""ADR 0056: hand-over actions refresh the state without adding a poll chain, in a real browser."""

import pytest

pytestmark = pytest.mark.ui

WAIT_MS = 15000
AGENT = "agent-one"
POLL_INTERVAL_MS = 2500
WINDOW_INTERVALS = 4
WINDOW_MS = POLL_INTERVAL_MS * WINDOW_INTERVALS
HAND_OVER_ACTIONS = 4
LISTENER = ".doc-listener"
STATE_PATH = "/api/state"
JITTER_REQUESTS = 1
START_HAND_OVER_JS = f"startHandOver('{AGENT}')"


@pytest.fixture
def slug(hub, page):
    created = page.request.post(f"{hub.url}/api/docs", data={"title": "Chains"}).json()["slug"]
    page.request.post(f"{hub.url}/api/listen", data={"doc": created, "agent_id": AGENT})
    return created


def count_state_requests_in_window(page):
    seen = []
    page.on("request", lambda request: seen.append(request.url) if STATE_PATH in request.url else None)
    page.wait_for_timeout(WINDOW_MS)
    return len(seen)


def test_adr_0056_hand_over_actions_do_not_raise_the_state_request_rate(hub, page, slug):
    page.goto(f"{hub.url}/{slug}/doc.html")
    page.wait_for_selector(LISTENER, timeout=WAIT_MS)
    before = count_state_requests_in_window(page)
    for _ in range(HAND_OVER_ACTIONS):
        page.evaluate(START_HAND_OVER_JS)
    after = count_state_requests_in_window(page)
    assert after <= before + JITTER_REQUESTS
