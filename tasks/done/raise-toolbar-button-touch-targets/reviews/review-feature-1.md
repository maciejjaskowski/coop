# Feature review, round 1: raise-toolbar-button-touch-targets (commit e0715c8)

Verdict: APPROVED

## Acceptance criteria
- [x] At 375 px each of the five buttons is >= 44x44. Tests pass (375 and 767).
- [x] 768 and 1440 keep the 26 px height. Tests pass.
- [x] No horizontal overflow at 375. Test passes. Toolbar wraps to two rows (see screenshots).

## Checks
- Same `max-md` classes as the Send button (v68) in `_template/doc.html`. Version 72 is max+1. Changelog entry present. `agents/ui-inventory.md` updated.
- `tests/ui/test_toolbar_button_touch_targets.py`: 21 passed (run outside the sandbox; the sandbox cannot launch the browser).
- `test_sticky_thread_header_and_toc_scroll_spy.py`: 42 passed (the file the implementer did not re-run).
- Mutation on a `git archive` copy: removed the max-md classes from `#collapse-all`. 2 tests failed (phone width, 767 width). Tests catch it.

## Findings
1. (Info, no action) The "Auto-open on new reply" checkbox label is not in the task scope. Not changed. Fine.
2. (Info, no action) Compared with `raise-send-button-touch-target`: same approach, same boundary tests (767/768). Consistent.

No blocking findings.
