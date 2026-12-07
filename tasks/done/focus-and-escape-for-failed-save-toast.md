---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P2
---

# Keyboard and language polish for the failed-save toast

## Problem
After the close button of `#resolve-save-error` is used, focus falls to BODY. Escape does not dismiss the toast. The message text ("... was not saved. The section is as before.") stays English in pl (`RESOLVE_SAVE_FAILED_SUFFIX`). The 8 s timer cannot be paused by hover or focus.

## Evidence
UI review 1 of dismiss-failed-save-toast-for-resolve-toggle, `tasks/done/dismiss-failed-save-toast-for-resolve-toggle/reviews/review-ui-1.md`, findings 1 to 4.

## Acceptance criteria
- [ ] After dismiss, focus goes to the Resolve toggle of the section.
- [ ] Escape dismisses the toast.
- [ ] The message text comes from a catalog key with a title placeholder, in en and pl.
- [ ] The auto-dismiss timer stops while the toast is hovered or has focus.

## Test plan
- UI tests at 375, 768 and 1440 px for each point, en and pl.

## Notes
- Non-blocking follow-up from the batch 19 reviews.

## Implementation
Template v132 (renumbered at merge from v127).
- `setResolveSaveError(message, sectionId)` remembers the section; `dismissResolveSaveError()` (close button and Escape on `document`) clears the message and focuses that section's `button.resolve-toggle`. The auto-dismiss timer does not move focus. A stop-failed message has no section, so focus stays.
- The timer stops on mouseenter and focusin of `#resolve-save-error` and restarts for the full time on mouseleave and focusout when neither `:hover` nor `:focus-within` holds. The text span got `pointer-events-auto` so the whole message counts as hovered.
- Criterion 3 was already met: `resolve.save_failed` has a `{title}` placeholder in en and pl (`RESOLVE_SAVE_FAILED_SUFFIX` no longer exists). A test now guards the pl text.
- Tests: 5 new tests in `tests/ui/test_0053_failed_save_toast_dismiss.py` (each at 375, 768, 1440): focus after click, Escape, hover hold, focus hold, pl text. The file passes 36/36. Without the fix 12 of the 15 new cases fail (the 3 pl-text cases pass, as the feature existed). Mutants (Escape check disabled; focusin hold disabled) each fail twice.
- Backend `pytest --ignore=tests/ui`: 657 passed. `scripts`: 172 passed. `tach check`: OK.
- Open questions: should a stop-failed message return focus to the thread-bar stop button? Not asked here.
- Rework round 1: `render()` restores focus to the Resolve toggle of a section when a poll rebuilt it while the toggle had focus (the dismiss focus was lost on the next refresh). The Escape handler ignores `defaultPrevented` events and events from input, textarea or contenteditable targets. New tests: focus stays after a poll, Escape in a text field keeps the message.
- Limitations: UI review screenshots are in `tasks/done/toast-focus-and-phone-wait/screenshots-ui1/`; the task itself adds no new markup.

## Review
- Feature review: round 1 APPROVED (r1 may have asked for changes before rework), round 2 APPROVED.
- Code review: round 1 CHANGES REQUESTED, fixed in rework round 1 (f663962); round 2 APPROVED.
- UI review: round 1 CHANGES REQUESTED, fixed; round 2 APPROVED: all 8 cases en+pl at 1440/1280/768/375; focus stays on the Resolve toggle 16/16 after dismiss by click and Escape; no focus stealing; Escape in the search input or a textarea does not dismiss; close button 24px at >=1280 and 44px at <=768; contrast 7.6:1; tests 42 + 12 passed.
- Follow-ups (P3): test-the-default-prevented-guard-of-the-failed-save-toast-escape-handler, reset-resolve-save-error-section-id-in-clear-resolve-save-error, keep-the-failed-save-toast-timer-held-when-a-new-message-arrives-while-hovered-or-focused, return-focus-to-the-thread-bar-stop-button-when-the-stop-failed-toast-is-dismissed, show-a-focus-ring-after-mouse-click-dismiss-of-the-failed-save-toast, test-the-failed-save-toast-dismiss-by-close-click-and-with-small-fake-clock-steps.
- Outcome: merged with template version renumbered v127 -> v132. Reports (review-feature-1, review-code-1, review-ui-1, review-ui-2) in `tasks/done/toast-focus-and-phone-wait/reviews/`; round 2 feature and code reports were not found as files, outcomes taken from the orchestrator. Screenshots in `tasks/done/toast-focus-and-phone-wait/`.
