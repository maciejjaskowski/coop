---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P3
---

# Remove untestable pre and li break-inside selectors from doc template

## Problem
`_template/doc.html` (lines ~884-885) lists `pre` and `li` in the `break-inside: avoid` rules for the two-column prose. No test can observe them, so they are dead weight.

## Evidence
- Code review of test-card-width-break-inside-avoid-rules, non-blocking note.

## Acceptance criteria
- [ ] The `pre` and `li` selectors are removed from the break-inside rules, or a test proves they matter.
- [ ] The template version is bumped and a changelog entry is added.
