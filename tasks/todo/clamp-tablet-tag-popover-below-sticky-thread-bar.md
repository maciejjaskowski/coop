---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P3
---

# Clamp the tablet tag popover below the sticky thread bar

## Problem
At 768 px and wider the tag editor popover still slides under the sticky `#thread-bar` when its `+tag` button scrolls under the bar. Template v128 clamps the popover only on the phone layout.

## Evidence
- UI review of ui-lang-and-popover-clamp (round 1), non-blocking note.

## Acceptance criteria
- [ ] At 768 px and wider the open tag editor popover never sits above the bottom of the sticky bars, or it closes when its `+tag` button leaves the viewport.
- [ ] UI test at 768 px and 1440 px: scroll the `+tag` button under the sticky bar with the popover open.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
