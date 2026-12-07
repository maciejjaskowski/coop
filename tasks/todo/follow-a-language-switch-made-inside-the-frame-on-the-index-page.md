---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Follow a language switch made inside the frame on the index page

## Problem
When the user switches language inside the doc frame, the index page keeps the old language.

## Evidence
- Follow-up from the reviews of batch ui-polish-and-i18n-sync (`tasks/done/ui-polish-and-i18n-sync/reviews/`).

## Acceptance criteria
- [ ] A language switch made inside the frame changes the index page language too, in both directions (en and pl).
- [ ] The choice persists after reload.

## Test plan
- A test per acceptance criterion where code changes; run the affected test file alone, then the backend suite.
