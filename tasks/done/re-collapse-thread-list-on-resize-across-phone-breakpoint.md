---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P1
---

# Re collapse thread list on resize across phone breakpoint

## Problem
`isPhoneLayout()` is read only in `selectDoc`. Resizing from 1280 to 767 px does not collapse the thread list until a thread is opened; resizing back to 768 px does not re-open it.

## Evidence
- Feature review of align-phone-breakpoint-js-with-tailwind-max-md, note 1.

## Acceptance criteria
- [x] A change of the phone breakpoint match updates the list collapse state. Amended: a `resize` listener plus `#phone-layout-probe` is used instead of a matchMedia change event, so Tailwind `max-md` stays the only definition of the breakpoint (accepted by the reviewers).
- [x] UI test resizes across 767/768 px and checks the list state each time.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- `index.html`: a `resize` listener compares `isPhoneLayout()` (the hidden `#phone-layout-probe`, shown under Tailwind `max-md`) with the previous value. On a change into the phone layout the list collapses when a thread is open (not saved); on a change out of it the list returns to the stored `leftPaneCollapsed` choice. `applyLeftPaneCollapsed` is called once per crossing, so a list that the reader reopened on a phone stays open during a resize inside the phone layout.
- `agents/ui-inventory.md`: phone layout text extended. `_template/doc.html` is not changed, so no template version bump (index.html has no version).
- Tests: `tests/ui/test_landing_page_phone_width.py` has 4 new tests (1280 to 767 to 768 to 767; stored choice survives a phone round trip; no thread open stays open; reopened list survives a resize inside the phone layout). File alone, 3 runs in a row: 12 passed each. Mutation (listener disabled in a copy): the crossing test fails.
- Screenshots: `screenshots/resize-1280-a.png`, `resize-767-a.png`, `resize-768-b.png`.
- Deviation from the acceptance text: it names a `matchMedia` change event. I used `resize` plus the probe, because a `matchMedia` query would repeat the 768 px number that the previous task (align-phone-breakpoint-js-with-tailwind-max-md) removed to keep Tailwind `max-md` the only definition. Behaviour is the same. Say so if the reviewer wants `matchMedia`.
- Limit: entering the phone layout with no thread open forces the list open (`applyLeftPaneCollapsed(Boolean(currentSlug))`), even if the stored choice was collapsed. The test `test_the_list_stays_open_on_a_phone_resize_without_an_open_thread` pins the open case only.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (batch `index-phone-and-i18n-polish`, 4 tasks). Reports in `tasks/done/index-phone-and-i18n-polish/reviews/`.
Outcome: APPROVED in round 1. Non-blocking nits: the gear sits left of the links row; an open thread iframe keeps its old language until reload; entering the phone layout with no thread open and a stored collapse opens the list; the doc page keeps its own earlier language control that writes the same key; the gear is the emoji-style glyph on macOS; 3 of the 4 new resize tests also pass with the listener removed; the `max-[768px]` classes are repeated.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: update-open-thread-iframe-language-on-storage-change, strengthen-resize-tests-so-each-fails-without-the-listener, use-one-phone-breakpoint-constant-for-gear-and-language-option-sizes, replace-emoji-style-gear-glyph-with-svg.
