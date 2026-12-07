---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P2
---

# Add missing chip label tests and assert the chip screenshot test

## Problem
Non-blocking notes from the reviews of localize-status-and-silent-chip-labels:
- No test covers the `not_started` chip or the non-silent `in_progress` chip labels in en and pl.
- `test_chip_screenshots_adr_0054` makes no assertion. It only writes screenshots.

The silent chip contrast (about 4.4:1) is tracked in `raise-silent-status-chip-contrast`.

## Evidence
`tasks/done/localize-status-and-silent-chip-labels/reviews/review-feature-1.md` (findings 4, 5), `review-code-1.md` (findings 6, 7), `review-ui-1.md` (finding 4).

## Acceptance criteria
- [ ] Tests check the `not_started` chip and the non-silent `in_progress` chip in en and pl, in the contents panel and the section header.
- [ ] `test_chip_screenshots_adr_0054` asserts something (for example, the chip is visible), or its name says that it only captures screenshots.

## Implementation
Changed `tests/ui/test_0054_status_and_silent_chip_labels.py`:
- `test_status_chips_come_from_the_catalog_adr_0054` now runs for all four statuses (`not_started`, `queued`, `in_progress`, `finished`) in en and pl. It checks the contents panel chip and the section header chip. The `in_progress` case has no clock advance, so it is the non-silent chip.
- `test_chip_screenshots_adr_0054` now asserts that the silent chip in the section header is visible before it takes the screenshot.

Tests run: the whole file, 18 passed. Mutation checks (catalog value changed in a temporary copy): `not_started` pl label and `in_progress` en label each make the test fail. The real worktree was not changed. The screenshot visibility assert was not mutated separately.

Open questions: none. Known limitation: the test run writes screenshots under `tasks/review/localize-status-and-silent-chip-labels/screenshots`; I deleted that directory and did not commit it.

## Review
- Feature review: round 1 APPROVED. Code review: round 1 APPROVED. UI review: N/A (tests only).
- Outcome: merged with batch test-tidy-2. Reports in `tasks/done/test-tidy-2/reviews/`.
