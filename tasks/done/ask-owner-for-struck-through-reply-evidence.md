---
ui_principle: Fidelity
adr: []
findings: []
severity: low
---

# Ask the owner for evidence of the struck-through reply

## Problem
The task `check-struck-through-text-in-pi-reply-rendering` found one cause: `~~x~~` in a reply becomes `<del>` (marked GFM, kept by DOMPurify) and is drawn with a line through. The owner's comment contains neither `~~` nor `<del>` (only single tildes), so the strike-through the owner saw is not explained.

## Acceptance criteria
- [ ] The owner gives a screenshot, or the exact reply text, of the struck-through reply.
- [ ] The cause of that strike-through is found and written down, or the case is closed as not reproducible.
- [ ] If it is a rendering bug, a new task with a test is filed.

## Test plan
- Reproduce with the exact reply text from the owner in a real browser (1440 and 375 px); record the rendered HTML.

## Review
Closed without evidence by the owner's decision on 2026-12-06 ("zamykamy bez dowodu"). The cause of the strike-through is not found. No rendering bug is filed.
