---
ui_principle: View Utilization
adr: [0051]
findings: []
severity: low
---

# Raise the +tag button touch target

## Problem
The `+tag` button is 28x16 px, below the 44 px touch target recommended for phones. See `raise-send-button-touch-target` for the same problem on the Send button. The same on the `upgrade` baseline.

## Acceptance criteria
- [x] At 375 px the `+tag` button is at least 44 px high and wide.
- [x] Layouts at 768 and above do not change, or the change is justified.

## Test plan
- UI test: at 375x800, `+tag` button box >= 44x44 px.

## Implementation

What changed:
- `_template/doc.html` (v77, max of all worktrees was v76): the `+tag` button gets Tailwind `max-md:inline-flex max-md:items-center max-md:justify-center max-md:min-h-[var(--touch-target-phone)] max-md:min-w-[var(--touch-target-phone)]`. `inline-flex` is needed because `min-height` has no effect on an inline button. Wider layouts do not change.
- `agents/ui-inventory.md`: the tag section documents the rule.
- `tests/ui/test_0051_tag_button_touch_target.py`: 375 and 767 px must be >= 44x44; 768 and 1280 px must have no min size.

Measured `+tag` size (getBoundingClientRect, width x height px):

| Viewport | Before | After |
|---|---|---|
| 1280 | 27.7 x 16 | 27.7 x 16 |
| 375 | 27.7 x 16 | 44 x 44 |

Screenshots (`screenshots/`): `before-375.png`, `after-375.png`, `before-1280.png`, `after-1280.png`.

Tests:
- New phone test failed before the fix (2 failed, 2 passed) and passes after (4 passed).
- Backend suite: 359 passed, 1 skipped.
- `tests/ui` run in full: see commit report.

Limits: the 44 px box adds height to the section header row at 375 px. `max-md` is max-width 767 px (same as the Send button task). Template v76 is also used by task `fix-purpose-line-comment-wording`: the merge agent may need to renumber.

## Review
Round 1 (commit 4379f41): feature APPROVED, code APPROVED, UI CHANGES REQUESTED for one point only: non-blocking, 768 px threshold, owner decision pending. At exactly 768 px the `+tag` button keeps its desktop size, because `max-md` is below 768 px while the rule says up to 768 px. The UI report is not an approval. Reports in `tasks/done/raise-tag-button-touch-target/reviews/`.
Evidence: `tests/ui/test_0051_tag_button_touch_target.py` 4 passed; mutation (max-md classes removed) fails the 375 and 767 tests; related UI files pass one at a time; backend 359 passed. UI review at 375: `+tag` is 44x44 for 0 tags, 3 tags, long tag and long mix (was 27.7x16); desktop boxes identical to `upgrade` at 1440/1280/768; no overflow. Screenshots in `tasks/done/raise-tag-button-touch-target/screenshots/`.
Merge: template renumbered v77 -> v80 (upgrade was at v79 after `fit-tag-editor-popover-at-375`), changelog oldest first; the `+tag` button line merged with the popover classes from v79; `agents/ui-inventory.md` now says "template v80".
Follow-up: `raise-tag-button-contrast` (+tag slate-400 about 2.6:1, already filed).
