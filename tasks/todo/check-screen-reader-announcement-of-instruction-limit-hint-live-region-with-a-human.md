---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Check the screen reader announcement of the instruction limit hint with a human

## Problem
`#instr-limit-hint` is a live region (role=status) created together with its text; not every screen reader announces such a region. The disabled New variant button cannot get focus, so aria-describedby helps only in browse mode.

## Evidence
- Follow-up from the reviews of batch ui-polish-and-i18n-sync (`tasks/done/ui-polish-and-i18n-sync/reviews/`).

## Acceptance criteria
- [ ] A person tests with at least one screen reader (for example VoiceOver and NVDA) and writes down if the hint is announced at the 20th variant.
- [ ] If it is not announced, a fix task is filed (for example an always present region).

## Test plan
- A test per acceptance criterion where code changes; run the affected test file alone, then the backend suite.
