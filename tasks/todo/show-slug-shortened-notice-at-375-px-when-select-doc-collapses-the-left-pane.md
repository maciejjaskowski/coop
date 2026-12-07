---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Show the slug shortened notice at 375 px when the select doc collapses the left pane

## Problem
At 375 px the left pane collapses when a doc is selected, so the notice that the slug was shortened is not visible.

## Evidence
- Follow-up from the reviews of batch ui-polish-and-i18n-sync (`tasks/done/ui-polish-and-i18n-sync/reviews/`).

## Acceptance criteria
- [ ] At 375 px the slug shortened notice is visible after select doc, in en and pl.
- [ ] No overflow at 375, 768, 1280 and 1440 px.

## Test plan
- A test per acceptance criterion where code changes; run the affected test file alone, then the backend suite.
