---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P1
---

# Show a sensible time instead of 0h00 in the proposal banner

## Problem
The shared note proposal banner shows "0h00" and the saved label shows "Last saved 0h00" instead of a relative time. Found in UI review 2 of hand-over-thread-to-a-fresh-agent (nit 3, pre-existing).

## Acceptance criteria
- [ ] The banner and the saved label show the same relative age as the other timestamps.

## Test plan
- UI test with a fixed clock.

## Implementation
- Template v119. The `{age}` of `shared_note.last_saved`, `shared_note.proposed_update` and `shared_note.proposed_newer` now comes from `updatedAgoLabel()` ("just now", "7m ago"; "przed chwilą", "7 min temu"), the label of the updated marker, instead of `relativeTimeLabel()` ("0h00"). `relativeTimeLabel()` stays for the contents list rows. No catalog change.
- New `tests/ui/test_0054_shared_note_relative_age.py` (8 tests, en and pl, Playwright fixed clock, saved label, "just now", proposal banner, newer-proposal banner): 8 passed. Mutation (back to `relativeTimeLabel` in a `git archive`-style copy): 6 of 8 fail.
- `agents/ui-inventory.md` notes the change. Screenshots: `screenshots/proposal-banner-pl.png`, `proposal-banner-en.png`.
- Open question: the saved label does not tick while the page stays open; it refreshes on the next render (as before).
- Limit: the age drops the hour/minute precision of the old label (now "1h ago", not "1 h 05 min").

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (batch `index-phone-and-i18n-polish`, 4 tasks). Reports in `tasks/done/index-phone-and-i18n-polish/reviews/`.
Outcome: APPROVED in round 1. Non-blocking nits: the gear sits left of the links row; an open thread iframe keeps its old language until reload; entering the phone layout with no thread open and a stored collapse opens the list; the doc page keeps its own earlier language control that writes the same key; the gear is the emoji-style glyph on macOS; 3 of the 4 new resize tests also pass with the listener removed; the `max-[768px]` classes are repeated.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: update-open-thread-iframe-language-on-storage-change, strengthen-resize-tests-so-each-fails-without-the-listener, use-one-phone-breakpoint-constant-for-gear-and-language-option-sizes, replace-emoji-style-gear-glyph-with-svg.
