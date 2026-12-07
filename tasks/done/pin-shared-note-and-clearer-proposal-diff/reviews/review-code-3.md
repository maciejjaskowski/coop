# Code review 3 - commit ad505f7

Result: APPROVED.

- Class `.shared-note-section` replaces the id literal (doc.html:567, both section templates). OK.
- Narrow cap: `--pinned-note-narrow-max-height: 25vh` is named (doc.html:566), used via `max-lg:!max-h-[var(...)]`. The `lg` breakpoint is 1024px; no bare number. OK.
- New test at 1000x720 uses named constants. Test count 8 matches the task file. OK.
- ui-inventory and task file say 25vh applies below the `lg` breakpoint (1024 px). OK.
- No new comments or magic constants. pytest: 283 passed, 1 skipped (UI tests not run here; review-ui-2 ran them, 41 passed on 8f2a02f).
