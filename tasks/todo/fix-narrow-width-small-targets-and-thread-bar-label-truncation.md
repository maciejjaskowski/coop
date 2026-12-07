---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P3
---

# Fix small targets and thread-bar label truncation at narrow widths

## Problem
Two pre-existing, non-blocking UI notes from the review of `localize-shared-note-section-title`:
- At 768 px and below the evidence link is 24 px high and the contents select is 29 px high. The rule is 44 px at 768 px and below.
- At 375 px the thread-bar label gets an ellipsis, so the shared note title can be cut off.

## Evidence
`tasks/done/localize-shared-note-section-title/reviews/review-ui-1.md` and `review-ui-2.md`; measurements in `tasks/done/localize-shared-note-section-title/screenshots-ui2/measurements.json`. Related: `tasks/todo/align-touch-targets-with-768-rule.md` (the select part may overlap).

## Acceptance criteria
- [ ] Evidence link and contents select are at least 44 px high at 768 px and below.
- [ ] The thread-bar label at 375 px is fully readable (wraps, or a shorter label), or the owner accepts the ellipsis.
- [ ] UI tests check these at 768 px and 375 px.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI tests at 375, 768 and 1440 px for the evidence link, contents select and thread bar, in en and pl.

## Notes
- Non-blocking follow-up from the review of `localize-shared-note-section-title`.
