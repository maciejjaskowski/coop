# Feature review 2: fix-landing-page-horizontal-scroll-at-375

Commit a040c11 on 61b6931.

## Acceptance criteria
1. At 375 px scrollWidth equals clientWidth: MET. Test passes, also with an 80-character unbreakable title and after a thread opens.
2. Layouts at 768+ unchanged: MET. `selectDoc` collapse runs only when `PHONE_LAYOUT` (max-width 767 px) matches; toggle `max-md:w-11` applies only below 768 px. Left pane 384 px at 768 and 1440 still asserted.

## Rework (UI finding 1)
- Open thread at 375: doc frame width > 0, no sideways scroll. MET.
- Toggle is 44 px wide and reopens the list (left pane visible, width > 0). MET.
- Collapse is not saved to localStorage, so the desktop preference is not changed.

## Tests (one file at a time)
- test_landing_page_phone_width: 6 passed
- test_wide_screen_utilization: 19 passed
- test_0054_language_switcher: 14 passed
- test_0051_slug_in_doc_list_frame_src: 2 passed
- test_0051_titles_in_doc_list_and_archive: 2 passed
- Backend: 370 passed
- Mutation (git archive copy, index.html reverted to 61b6931): open-doc and reopen-list tests FAIL; the other 4 pass. Real worktree not changed.

## Out of scope (accepted)
Long-title card clipping, list touch targets, contrast, exactly 768 px.

## Findings
1. No blocking findings.

APPROVED
