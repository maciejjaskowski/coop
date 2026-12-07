---
ui_principle: Readability
adr: [adr/0017-optimistic-client-side-echo.md]
findings: []
severity: low
priority: P2
---

# Wrap long lines left by remove-sent-stale-time-limit

## Problem
Four lines are much longer than their neighbours: CONTEXT.md (Optimistic (pending) echo, about line 136), the agents/ui-inventory.md bullet "No time limit for `sent`", the adr/0017 bullet "A comment with Send status `sent` ...", and the template v102 history line.

## Acceptance criteria
- [ ] Each of the four is wrapped like its neighbours; no wording change.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Rewrapped, no wording change: `CONTEXT.md` (Optimistic (pending) echo), `agents/ui-inventory.md` ("No time limit for `sent`"), `adr/0017-optimistic-client-side-echo.md` (bullet "A comment with Send status `sent` ..."), and the v102 history entry in `_template/doc.html` (history comment only, no behaviour change, no version bump).
- New test `tests/test_0017_sent_comment_documentation_is_wrapped.py`: one case per passage, max 85 columns for markdown and 100 for the template history entry.
- Tests run: the new test and `tests/test_doc_html_template_copy.py`, `tests/test_template_version_tagging.py` passed. Mutation in a `git archive` copy of the previous commit (unwrapped text): all 4 cases failed.
- Open question: the limits 85 and 100 follow the neighbours; the owner may prefer other numbers.

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
Follow-ups: clear failure when a first-line prefix is missing; rationale for the 85/100 limits in `agents/dev-practices.md`.
