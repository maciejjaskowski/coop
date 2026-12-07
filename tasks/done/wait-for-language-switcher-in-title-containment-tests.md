---
ui_principle: Reliability
adr: []
findings: []
severity: low
priority: P2
---

# Wait for #language-switcher in the title containment tests

## Problem
The tests in `tests/ui/test_0051_long_title_containment.py` can measure the page before `#language-switcher` is rendered. This is a possible timing race. A 1280 px flake did not reproduce in 5 runs.

## Evidence
- UI review of fix-long-title-overflow-and-doc-list-clipping (non-blocking).

## Acceptance criteria
- [ ] Each test waits for #language-switcher before it measures.
- [ ] The file passes 10 runs in a row.

## Test plan
- Run the file 10 times.

## Implementation
- Test file: `tests/ui/test_0051_long_title_containment.py` only. The doc-page test now waits for `#language-switcher` (after the heading) before it measures the page and the switcher edge.
- Only the doc-page test measures `#language-switcher`. The doc-list tests never touch it, and the list page has no switcher (it exists in `_template/doc.html` only), so waiting there would time out. They are unchanged.
- Tests run: file passed 10 runs in a row (8 passed each). Mutation on a copy: replacing the awaited selector with a missing one fails the 375 px doc-page test (2/2 runs), so the wait is exercised.
- Limits: the old flake did not reproduce, so the fix is judged by the wait being present and exercised, not by a before/after flake rate.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test only). No findings; no rework. Batch `ui-test-hardening` (four tasks, one branch). The reviewer reports were not found on disk at merge time, so `tasks/done/ui-test-hardening/reviews/` holds no report files.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
