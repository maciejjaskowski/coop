---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Fix ui config timings inventory line and extend tests

## Problem
- `agents/ui-inventory.md` still says "template v110" on the line about the display timings, which now also covers the index and archive pages.
- The env override test covers only `list_poll_ms`.
- The scroll delays have no UI test of their own.

## Evidence
- Review of move-list-and-archive-page-timings-to-config-yaml, non-blocking notes.

## Acceptance criteria
- [ ] The inventory line names the pages and the right versions (template v110 for the doc page; index and archive pages separately).
- [ ] The env override test covers every list-page timing key, not only `list_poll_ms`.
- [ ] A UI test checks the scroll delays come from config.

## Test plan
- Run `tests/test_ui_config_display_timings.py` and the new UI test.

## Implementation
Changed: agents/ui-inventory.md timings line now names doc page (template v110), index page and archive page separately. tests/test_ui_config_display_timings.py: env override test is now parametrized over every ui key (asserts full model equals defaults plus the one override); the list_poll_ms-only env test is removed as redundant. New tests/ui/test_ui_config_scroll_delays.py (2 tests) records setTimeout delays in the page and asserts the configured save and restore delays are used. Tests: backend tests/test_ui_config_display_timings.py 81 passed; UI file 2 passed (scripts/ui_review_env.sh). Mutation checks (each twice, git archive copy): env skipped for scroll_restore_delay_ms -> 3 failed; index.html hardcoded save delay -> 1 failed; hardcoded restore delay -> 1 failed. Open questions: no ADR covers config timings, so the new test names carry no ADR number. Limits: the UI test checks timer delays passed to setTimeout, not wall-clock behaviour.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
