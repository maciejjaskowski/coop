---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P2
---

# Add hover and focus states to tag button contrast test

## Problem
`tests/ui/test_0051_tag_button_contrast.py` checks the rest state only. Hover and focus colours were checked by hand (at least 6.29:1).

## Evidence
- Code review of raise-remaining-slate-400-text-contrast, non-blocking note 2.

## Acceptance criteria
- [ ] The test hovers and focuses each control and asserts at least 4.5:1.
- [ ] Mutating a hover colour to slate-400 makes the test fail.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- Test-only change: `tests/ui/test_0051_tag_button_contrast.py` has a new test `test_small_text_keeps_aa_contrast_when_hovered_or_focused`: for the +tag button, "+ new action", "✎edit", the default section hint and the tag input placeholder it hovers, then focuses, the first visible control (the tag editor is opened first for the input) at 375 and 1440 px and asserts at least 4.5:1. No template change, so no template version bump.
- Tests run: the file alone, 36 passed. Mutations in a copy: +tag hover `indigo-600` to `slate-400` gives 2 failed; "✎edit" hover `slate-800` to `slate-400` gives 2 failed. Backend 629 passed, `tach check` OK.
- Open questions: none. Limits: the default section hint has no hover or focus style, so its checks repeat the rest state; the file now takes about 100 s (36 browser cases), which is long for one UI file.
- Screenshots: none (no visible change).

## Review
Batch tag-popover-ui. Round 1: UI APPROVED; feature and code CHANGES REQUESTED (1 low: stray `md:shrink-0`). Round 2 (commit 3b8f658): feature APPROVED, code APPROVED (UI round 1 approval stands). Non-blocking notes: phone popover not clamped below the sticky bar; popover can overlap its own button when neither side has room; 768 px touch-target boundary (tests treat 767 as the last phone width); contrast test slow (about 100 s); new test constants mid-file. Reports and screenshots in `tasks/done/tag-popover-ui/`; the notes are filed as follow-ups in `tasks/todo/`.
Outcome: merged.
