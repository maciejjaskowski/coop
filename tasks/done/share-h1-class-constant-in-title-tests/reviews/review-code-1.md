# Code review 1: share-h1-class-constant-in-title-tests

Commit 08d0021 vs upgrade. Verdict: APPROVED

## Checklist (agents/REVIEW_CODE.md)
- Comments in code: none added.
- Magic constants: `TITLE_H1_CLASS` is a test expectation of the template markup, not runtime config. No config.yaml entry needed. Hard-coded, not derived (see finding 1).
- agents/coop-api.md: no API change, in sync.
- agents/architecture.md flags: no change, in sync.
- Test file names: unchanged; no ADR (adr: none).

## Tests
- `pytest -q -p no:tach` on both files: 6 passed.
- Mutation (git archive copy in $TMPDIR, title unescaped): 2 escape tests fail. See feature review.

## Findings
Blocking: none.
Non-blocking:
1. Hard-coded constant can drift from `_template/doc.html` line 821, but drift makes the tests fail, so it is detected.
2. A fixture that returns a module constant adds indirection. A plain import from a helper module would be simpler. Importing from `conftest` is awkward, so the fixture is acceptable.
3. `page_for` is still duplicated in both files (noted in the task as out of scope).
