---
adr: [0052]
ui_principle: No surprises
findings: []
severity: low
---

# Show the sensitive-mode note in the sticky thread bar

## Problem
In sensitive mode the line "Sensitive mode: unsent text is not saved." sits in the thread header. In a long thread it scrolls out of view: with the last of 12 sections focused it is about 2200 px (1440) and 3100 px (375) above the viewport. A user who types far down the page does not see it. Found by the UI review of `sensitive-mode-keeps-drafts-in-memory` (round 3, N1).

## Acceptance criteria
- [x] While the user types a comment far down a long thread, the note is visible: in the sticky thread bar or near the comment box.
- [x] Checked at 1440, 1280, 768 and 375: no overlap with the title or the badge, no horizontal scroll.
- [x] With the mode off the note is not shown.

## Notes
- See `tasks/done/sensitive-mode-keeps-drafts-in-memory/reviews/review-ui-3.md` (screenshots `r3-on-scrolled-*.png`).
- The sticky thread bar is described in `tasks/done/sticky-thread-header-and-toc-scroll-spy.md`.

## Implementation
- Template version 93 (was 89 before the merge of upgrade) (`_template/doc.html`), ADR 0052 (`adr: none` for the commit; no new ADR). `#sensitive-note` moved from the page header into the second row of the sticky `#thread-bar`, after the purpose line. The purpose line truncates first; the note is never cut off at 1440, 1280, 768 and 375.
- `#thread-bar` is now two rows: row 1 breadcrumb and `#toc-select`, row 2 purpose and note. Height is unchanged (56 px), so the note gets the full bar width at 375.
- The note text comes from catalog key `sensitive.note` (en and pl) through `data-i18n-text` (after the merge of upgrade; before it was `t()` and `renderSensitiveNote()`), so a language switch refreshes it. It is plain text (`textContent`).
- Mode off: the note stays hidden.
- Tests: `tests/ui/test_0052_sensitive_note_in_thread_bar.py` (12-section thread scrolled to the end, 4 widths: visible in the bar, no overlap with the title, not cut off, no horizontal scroll; pl text; hidden with the mode off). Also run: `test_sticky_thread_header_and_toc_scroll_spy`, `test_0052_sensitive_mode_memory_only`, `test_0054_language_switcher` (all pass). Backend: 386 passed.
- Screenshots: `tasks/done/show-sensitive-note-in-sticky-thread-bar/screenshots/` (1440, 768, 375, scrolled to the end with text typed). 1280 is covered by the test only.
- Docs: `agents/ui-inventory.md` updated.
- Limits: the note sits in the bar, not near the comment box; the toc select moved into row 1 of the bar (same look).

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (all with non-blocking findings only). No round 2. Reports in `tasks/done/show-sensitive-note-in-sticky-thread-bar/reviews/`; screenshots in `screenshots/`.
Merge: `upgrade` was merged into the branch. Upgrade moved all static chrome strings into the catalog with `data-i18n-*` attributes (template v91), which conflicted in 10 places with this task. Resolution: upgrade's catalog and `UNSENT_NOTE_KEY` code kept; `renderSensitiveNote()` and the `SENSITIVE_BADGE_HINT` use dropped (the `data-i18n-title="sensitive.hint"` loop of upgrade sets the hint on `#sensitive-note` wherever it sits); the two-row `#thread-bar` kept with `data-i18n-aria-label` on the breadcrumb and the toc select, and `data-i18n-text="sensitive.note"` on the note in row 2; the old note in the page header removed. Template version is v93 (upgrade was at v92). Only the ADR is `adr/0052-persist-drafts-in-local-storage.md` (sensitive mode is an amendment of it); the commit message of the task said `adr: none`.
Non-blocking follow-ups:
- Unnamed `wait_for_timeout(100)` in `open_long_thread`; no test with a long purpose line or long title: `name-test-constants-in-sticky-note-and-search-tests` (and the test gap there).
- `#toc-select` is about 28 px high at 768 px and below (pre-existing): `raise-toc-select-touch-target`.
- Touch targets at exactly 768 px: non-blocking by owner decision ("poprawimy kiedy indziej"). The UI report is not an approval for that point: `align-touch-targets-with-768-rule`.
- `test_sticky_thread_header_and_toc_scroll_spy` failed once under heavy parallel load and passed on reruns (timing flake).
