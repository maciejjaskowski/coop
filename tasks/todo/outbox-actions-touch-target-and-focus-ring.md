---
ui_principle: Touch target
adr: [adr/0017-optimistic-client-side-echo.md]
findings: []
severity: low
priority: P3
---

# Give the Outbox retry now and copy text actions 44 px targets and a focus ring

## Problem
At 375 px the "retry now" and "copy text" buttons in the Outbox are about 52x20 px, and they have no visible focus-visible outline. Found in the UI review of task remove-sent-stale-time-limit (unchanged by it). Consider text-xs for the 10 px label too.

## Acceptance criteria
- [ ] Both buttons are at least 44 px high and wide at 375 px.
- [ ] Both show a focus-visible outline.

## Test plan
- A test per acceptance criterion; each fails without the fix.
