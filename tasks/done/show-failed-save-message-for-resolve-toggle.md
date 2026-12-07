---
ui_principle: No lost communication
adr: [adr/0053-resolve-section-action.md]
findings: []
severity: low
---

# Show a message when saving the Resolve toggle fails

## Problem
`setSectionResolved()` reverts the optimistic state when `PUT /api/section/resolved` fails. The user sees the button flip back and gets no message, so the user does not know the action failed. Found in the review of `resolve-section-action`.

## Acceptance criteria
- [ ] When the save of a Resolve or Unresolve action fails, the page shows a short message that names the section and says the change was not saved.
- [ ] The state of the section is the same as before the click.
- [ ] The message is escaped, and it is reachable by keyboard and screen reader (status role).

## Test plan
- UI test: make `PUT /api/section/resolved` fail (route abort or 500), click Resolve, and check that the message shows and the section is not Resolved.
- UI test: a successful save shows no message.

## Implementation
- `_template/doc.html` (v72, v73): `#resolve-save-error` (`role="status"`, hidden when empty) is a box fixed to the bottom of the viewport, 14 px, so it is visible wherever the section is and moves no content. `setSectionResolved()` clears it on each click; on a failed save (network error or non-2xx) it reverts the optimistic state and writes "<section title> was not saved. The section is as before." with `textContent`, so the title is escaped (ADR 0051).
- `tests/ui/test_0053_resolve_section_action.py`: new tests, among them message in viewport after a failed PUT on section 10 of 12 at 375/768/1440, no content shift, focus returns to the Resolve button, message survives a poll re-render; the text constant `RESOLVE_SAVE_FAILED_SUFFIX` is shared with the test; first three tests (500 response shows a status message naming the section and keeps the state; a hostile title stays text; a successful save shows no message). They failed before the fix.
- `agents/ui-inventory.md` updated.
- Tests: backend 349 passed, 1 skipped. UI file: 20 passed plus 1 setup error from a `Page.goto` load timeout in an unrelated test (flaky, a different test each run). Screenshots below the fold: `tasks/review/show-failed-save-message-for-resolve-toggle/screenshots/below-fold-after-{375,1440}.png`.
- Open questions: none. Limitation: the message stays until the next Resolve click; it has no timeout.

## Review
Round 1 (commit ef8a92b): feature CHANGES REQUESTED, code APPROVED with notes, UI CHANGES REQUESTED. Blocking (UI): the message was a non-sticky block above the columns, so it was off screen when the section was far down (top at -2681 px at 375). Minor: 24 px layout shift, 12 px text.
Round 2 (commit 06b705d): feature APPROVED, code APPROVED, UI APPROVED. Fix: a fixed toast (14 px semibold, `pointer-events-none`, `role=status`) that is in the viewport wherever the section is, with no layout shift. Reports in `tasks/done/show-failed-save-message-for-resolve-toggle/reviews/`, screenshots in `tasks/done/show-failed-save-message-for-resolve-toggle/screenshots/`.
Evidence: `tests/ui/test_0053_resolve_section.py`-family UI file 20 passed (reviewer); toast bottom 784 of 800 px at 375, 768 and 1440; contrast 7.60:1; two mutations caught (8 and 4 failures).
Merge: template renumbered v73 -> v82 (upgrade was at v81), changelog oldest first; `agents/ui-inventory.md` mentions v82.
Non-blocking: the toast stays until the next Resolve click (no auto-dismiss or close control) and is 58 px tall at 375, covering a strip of content. Follow-up filed: `dismiss-failed-save-toast-for-resolve-toggle`. Focus after a poll re-render goes to body (old `render()` behaviour, out of scope).
