---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Hint shows the total agent count instead of the hidden count

## Problem
`listeners.more_hint` says "Agents: N. Scroll the list to see all." with N the total, not the number of agents that are cut off.

## Evidence
- Follow-up from feature review 2 of listener-stop-ux (finding 5).

## Acceptance criteria
- [ ] The hint names the hidden count, or the text states clearly that N is the total; en and pl catalogs match.

## Test plan
- A test per acceptance criterion; each fails without the fix.
