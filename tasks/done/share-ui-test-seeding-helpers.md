---
adr: []
findings: []
severity: low
---

# Share UI test seeding helpers

## Problem
The doc-seeding loop (create doc, post sections) repeats in `tests/ui/test_send_button_visible_at_375.py` and `tests/ui/test_contents_panel_layout.py`. `COMMENT_BOX` is repeated in about 6 UI test files.

## Acceptance criteria
- [x] One shared helper in `tests/ui/conftest.py` seeds a doc with sections.
- [x] One shared `COMMENT_BOX` constant is used by all UI tests.
- [x] UI suite still passes, one file at a time.

## Test plan
- Run each UI test file; no behavior change.

## Implementation
- Added `tests/ui/seeding.py` with `COMMENT_BOX`, `VISIBLE_COMMENT_BOX` and `seed_doc`. It is a plain module beside `conftest.py`, not `conftest.py` itself, because tests import the constants at module level and `tests/conftest.py` and `tests/ui/conftest.py` share the module name `conftest`.
- 9 UI test files import `COMMENT_BOX` (and `VISIBLE_COMMENT_BOX`) from it.
- `test_send_button_layout.py`, `test_toolbar_button_touch_targets.py`, `test_contents_panel_layout.py` and `test_wide_screen_utilization.py` seed through `seed_doc`.
- `agents/TESTING.md` documents the helpers.
- Tests: each changed UI file run alone, all pass; backend suite 361 passed.

## Review
Round 1 (commit 93b2176): CHANGES REQUESTED (one docs fix in `agents/TESTING.md`, bullet order). Rework commit d2c895d: feature APPROVED, code APPROVED, UI N/A (test-only). The round 1 reports are in `tasks/done/share-ui-test-seeding-helpers/reviews/`.
Honest notes: deviation, documented and accepted: the helpers live in `tests/ui/seeding.py` instead of `tests/ui/conftest.py`. Follow-up `use-seed-doc-in-remaining-ui-tests` (tab-walk test, sticky thread header test inline selector, repeated create-doc loops).
