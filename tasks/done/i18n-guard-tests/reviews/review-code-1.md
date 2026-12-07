# Code review 1: i18n-guard-tests

Verdict: CHANGES REQUESTED (one real fix; the rest is clean)

Checked against `agents/REVIEW_CODE.md` and `agents/dev-practices.md`.

Findings
1. (medium) False negative for nested template literals: see `review-feature-1.md` finding 1. `INTERPOLATION` in `tests/test_0054_no_hard_coded_visible_strings.py` strips conditional markup together with its literals (verified by mutation on line 2049 of `_template/doc.html`).
2. (low, docs) `agents/TESTING.md` "Message catalog guards" does not list the known gaps (nested conditional markup, concatenation outside listed sinks, backtick strings). Add one sentence.
3. (low, docs) `agents/prd.md` 4.5 and `agents/ui-inventory.md` add long unwrapped lines (over 85 columns) next to wrapped neighbours. dev-practices says to wrap new passages at 85. Rewrap the new text.
4. (info) `agents/architecture.md` ADR 54 line names two guard tests; `test_0054_server_rendered_catalog.py` and `test_0054_no_dynamic_literals.py` also exist. Optional.

Clean
- No comments in the test file; the docstring is the one-line ADR header, as in sibling tests.
- No magic constants beyond named regex and path constants; no env reads.
- File and test names carry ADR 0054 (`test_0054_...`, `_adr_0054`).
- Self-tests cover literal text node, literal attribute, displayed property and `confirm`, and the ignore cases.
- `CONTEXT.md` Message catalog entry updated; no new term needed. `agents/coop-api.md`: no API change.
- Suite 665 passed; tach OK; `scripts` failures are only the stale CSV pair.
