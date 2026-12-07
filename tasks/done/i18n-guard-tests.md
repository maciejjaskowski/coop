---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
priority: P2
---

# Guard tests: catalog completeness and no hard-coded strings

## Problem
Without guards, new literals and missing keys return. Part 7 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [x] A test fails when the key sets of the catalogs differ from the English set.
- [x] A static test scans `_template/doc.html` for user-visible literals outside the catalog; the rule is defined in this task and written in `agents/TESTING.md`.
- [x] `agents/prd.md` 4.5, `agents/ui-inventory.md`, `CONTEXT.md` and `agents/architecture.md` match the final state.

## Test plan
- Backend: add a key to `en` only and check that the test fails.
- Static test: add a literal to the template and check that the scan fails.

## Notes
- Depends on all other `i18n-*` tasks (run last).
- Split from the former `full-i18n` task.

## Implementation
- Added `tests/test_0054_no_hard_coded_visible_strings.py`: scans `_template/doc.html` outside `MESSAGE_CATALOGS` for a literal markup text node, a literal `title`/`aria-label`/`placeholder`/`alt` attribute, and a literal assigned to a displayed property or passed to `alert`/`confirm`/`prompt`. Three self-tests show the scan catches a literal and ignores catalog calls, `{{...}}` and entities.
- Key-set equality of the catalogs was already tested (`tests/test_0054_catalog_keys.py`, `tests/test_0054_server_rendered_catalog.py`); no change needed.
- The rule is written in `agents/TESTING.md` ("Message catalog guards"). `agents/prd.md` 4.5, `agents/ui-inventory.md`, `CONTEXT.md` and `agents/architecture.md` name the guards and drop the "remaining i18n-* tasks" text. The template is untouched, no version claim.
- Mutation check (unique temp dir, deleted after; each twice): literal text node, literal attribute, literal `textContent` / `confirm`, key added to `en` only: each fails the matching test.
- Tests: full suite 665 passed; scripts 172 passed (CSV check passes); bridges 117 passed; tach check OK.
- Open questions: none.
- Rework round 1: the scan now unwraps `${...}` (innermost first) and scans the nested template literals, so a literal in conditional markup is caught (self-test added; mutations on lines 1956, 2049 and 3448, each fails). New passages wrapped at 85; the ADR 54 line of `agents/architecture.md` names all four guard tests.
- Limitations: a heuristic scan. It misses a literal built by string concatenation outside the listed sinks, text nodes inside a JS string that contains a backtick, and a literal passed through a helper that sets the text.

## Review

### Round 1
- Feature: CHANGES REQUESTED. Code: CHANGES REQUESTED. The scan did not unwrap nested `${...}`, so a literal inside conditional markup was a false negative.
- Rework: the scan unwraps `${...}` innermost first and scans the nested template literals; self-test and mutations on lines 1956, 2049 and 3448 added.

### Round 2
- Feature: APPROVED. Code: APPROVED. UI: N/A (no markup or JS change).
- Gaps documented in `agents/TESTING.md` and in Limitations above (concatenation outside the sinks, backtick inside a JS string, helper-set text).
- Note: the round 2 report files were not present in the task worktree at merge time; only `review-feature-1.md` and `review-code-1.md` are kept in `reviews/`.

### Outcome
Merged. Follow-up filed: `scan-object-brace-interpolations-nested-more-than-one-level-in-hard-coded-string-guard` (P3).
