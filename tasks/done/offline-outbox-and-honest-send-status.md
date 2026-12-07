---
ui_principle: [No lost content, No lost communication]
adr: [0017, 0004, 0002]
findings: [C-02, C-03, C-08, C-09]
severity: high
---

# Offline outbox and honest send status

## Problem
When the hub is down or the network is off, the user presses Send and the comment is cleared from the box. The page then shows it as "wysłano, czeka na odczytanie" (sent, waiting to be read), but the comment never left the browser. After a reload it is gone and the agent never sees it. This is data loss with a false status, and the user cannot know it happened.

## Evidence
- C-02: tasks/review_ui/screenshots/c-hub-down-draft-1440.png, tasks/review_ui/screenshots/c-hub-down-after-send-1440.png
- C-03: tasks/review_ui/screenshots/c-offline-after-send-1440.png, tasks/review_ui/screenshots/c-offline-back-online-1440.png, tasks/review_ui/screenshots/c-hub-back-1440.png
- C-08: tasks/review_ui/screenshots/c-offline-after-send-1440.png, tasks/review_ui/screenshots/c-offline-back-online-1440.png
- C-09: tasks/review_ui/screenshots/c-offline-status-1440.png

## Acceptance criteria
- [ ] The comment box is not cleared until the POST returns ok.
- [ ] A comment that is not yet confirmed shows state "sending" (or "failed - retry"), never "sent, waiting to be read".
- [ ] "Sent, waiting to be read" shows only after the server confirmed the POST.
- [ ] Every unsent comment is stored in a persistent outbox in the browser (localStorage), with its client id (the id already used by ADR 0017).
- [ ] The outbox survives a reload and a tab close: after reload the comment is still visible as "not sent".
- [ ] The outbox retries with backoff. When the hub is back, the comment reaches the server once (no duplicate; same client id).
- [ ] A failed item has two actions: "retry now" and "copy text".
- [ ] When the hub is unreachable, a sticky offline banner shows with high contrast and is never covered by the Contents panel. Each failed message is also marked on its own.
- [ ] The pending echo no longer lingers forever without an error (closes the gap noted in the Consequences of ADR 0017).

## Test plan
- Backend (file named after ADR, e.g. test_0017_comment_idempotent_client_id.py): POST the same comment twice with the same client id; assert one entry in comments.jsonl and that earlier lines are byte-identical (append-only, ADR 0006).
- UI suite (separate file): with Playwright, stop the hub (ephemeral port), type and send a comment, assert status is "not sent" and not "sent"; reload, assert the item is still there; restart the hub, assert it is delivered once and the label changes to "sent".
- Manual Playwright check with screenshots at 1440 wide: banner visible, not under the Contents panel.
- Each test below 0.1 s; fake the agent, no real LLM.

## Notes
- ADR 0017 needs an amendment: it says there is "no timeout or retry/failure state". This task adds both.
- Decision for the product owner: how long does a stuck "sending" item stay before it is shown as failed (suggest 10 s)?
- Related tasks: persist-drafts-across-reload (same storage mechanism; design one localStorage module for both).

## Implementation

What changed
- Browser (`_template/doc.html`, template version 47): pending comments carry a send status (`sending`, `failed`, `sent`). The label "sent, waiting to be read" shows only after the POST returned ok. The comment box is cleared only after ok. Unsent comments are stored in an outbox in `localStorage` (key `<prefix>:<doc slug>`), restored and retried on load, retried with exponential backoff, on a good poll after an outage, and on the `online` event. A failed comment shows "not sent, will retry", "retry now" and "copy text". A fixed red `#offline-banner` (z-50, above the Contents panel) shows when the hub is unreachable or a send failed.
- Backend: `POST /api/comment` is idempotent on the client id (`src/interactive_docs/routes_comments.py`), returns `{ok, id}`. New `config.yaml` (`outbox:` section) loaded in `storage.py` with env override `INTERACTIVE_DOCS_OUTBOX_<KEY>` (and `INTERACTIVE_DOCS_CONFIG` for the file path); the doc page gets it through the `{{OUTBOX_CONFIG}}` placeholder (`routes_docs.py`). `pyyaml` added to `requirements.txt`.
- Docs: ADR 0017 amendment (Proposed), `agents/architecture.md` index, `agents/coop-api.md`, `CONTEXT.md`.
- Tests: `tests/test_0017_comment_idempotent_client_id.py`; two existing tests adapted to the new placeholder/config.

Decisions (product owner can change)
- Stuck "sending" limit: 10 s (`request_timeout_ms`), then the request is aborted and the item shows as failed.
- Backoff: 2 s base, factor 2, max 60 s (all in `config.yaml`).
- Labels are now English ("sent, waiting to be read" replaced the Polish text).
- A comment is also retried at once when the user sends the same text again, instead of making a duplicate.
- Other composers (new sub-thread, new section) still post directly, not through the outbox.

Verification
- `pytest`: all pass except `test_token_usage.py`, which needs port binding (sandbox); see final report.
- Real Chrome, hub on port 8201, test `tests/ui/test_0017_offline_outbox.py` (marker `ui`; screenshots were taken earlier with a throwaway driver): hub stopped, comment sent at 1440x900 and 1280x720: banner visible, text kept in box, red "not sent" bubble, no "sent" label; hub restarted: delivered once, label "sent", box cleared. Reload with POST blocked: item still shown as not sent, "retry now" delivers it once.
- Screenshots in `tasks/review/offline-outbox-and-honest-send-status/` (`after-*`). Before: `tasks/review_ui/screenshots/c-*`.
- Browser tests are in `tests/ui/test_0017_offline_outbox.py` (marked `ui`, outside the 0.1 s budget by design).

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 48383c2.

### Follow-ups

- The literals "outbox" and "config.yaml" are inline in `storage.py`. Name them as constants. Also review where `comment_exists` is placed.
- Other composers (sub-thread, section) bypass the outbox.
- The first retry after a restore uses the base backoff.
- A double Send after a failed send has no test.
- A comment that reached the server but is not landed disappears from the thread after reload. Check against ADR 0017.
