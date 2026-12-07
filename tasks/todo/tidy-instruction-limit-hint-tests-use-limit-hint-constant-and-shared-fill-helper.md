---
ui_principle: Testing
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Tidy the instruction limit hint tests: use the LIMIT_HINT constant and a shared fill helper

## Problem
In `tests/ui/test_0056_agent_instructions_editor.py` the limit hint tests repeat the hint selector and the code that fills variants to the limit, and the CONTRAST_SCRIPT uses unnamed numbers.

## Evidence
- Follow-up from the reviews of batch ui-polish-and-i18n-sync (`tasks/done/ui-polish-and-i18n-sync/reviews/`).

## Acceptance criteria
- [ ] The tests use one `LIMIT_HINT` constant for the hint selector.
- [ ] One shared `fill_variants_to_the_limit` helper replaces the repeated fill code.
- [ ] The numbers in CONTRAST_SCRIPT are named constants.
- [ ] No test changes behaviour; the file still passes and the mutation checks still fail as before.

## Test plan
- A test per acceptance criterion where code changes; run the affected test file alone, then the backend suite.
