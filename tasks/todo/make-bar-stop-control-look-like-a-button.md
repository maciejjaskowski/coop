---
ui_principle: Clean slate
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Make the thread bar stop control look like a button

## Problem
The bare stop glyph plus count in #thread-bar-stop-listeners can read as a status count (UI review 1, finding 1).

## Evidence
- [ ] At 1280 px and wider the control has a border or a visible Stop word; contrast and 44 px target at 768 px and below unchanged.

## Acceptance criteria
- Finding from the put-listener-stop-control-in-sticky-thread-bar review (see tasks/done/put-listener-stop-control-in-sticky-thread-bar/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.
