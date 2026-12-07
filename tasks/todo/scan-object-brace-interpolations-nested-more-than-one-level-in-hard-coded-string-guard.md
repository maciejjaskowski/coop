---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P3
---

# Scan object-brace interpolations nested more than one level in the hard-coded string guard

## Problem
`tests/test_0054_no_hard_coded_visible_strings.py` unwraps `${...}` interpolations that hold object braces only one level deep. An interpolation with object braces nested more than one level is not unwrapped, so a literal inside it is not scanned (false negative). The current `_template/doc.html` has no such case. Found in review of `i18n-guard-tests`.

## Acceptance criteria
- [ ] The scan unwraps interpolations with object braces at any nesting depth.
- [ ] A self-test with a literal in a deeply nested interpolation fails the scan.

## Test plan
- Add a self-test string with two levels of object braces inside `${...}` and a literal text node; the scan must report it.
