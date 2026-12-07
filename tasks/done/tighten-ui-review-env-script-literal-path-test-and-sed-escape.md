---
adr: []
findings: []
severity: low
priority: P2
---

# Tighten the literal-path test and the sed escape in ui_review_env.sh

## Problem
Small nits left after `fix-ui-review-env-script-nits`:
- The test `test_run_pattern_matches_the_python_path_literally` in `scripts/test_ui_review_env.py` (dotted-path case) only asserts exit code 0. A second assertion on the "running" count would show the intent.
- `PW_PYTHON_PATTERN` escapes `/`, which is not special in ERE.
- The sed bracket expression `[][\.*^$+?(){}|/]` was verified on macOS (BSD sed) only, not GNU sed.
- `PW_BIN_DIR` is computed and then `basename` is taken again; `PW_VENV_DIR` is computed even when unused.

## Evidence
- Code review 1 and feature review 1 of `fix-ui-review-env-script-nits`.

## Acceptance criteria
- [ ] The literal-match test asserts the "running" count as well as the exit code.
- [ ] `/` is no longer escaped, or a comment-free test shows why it must be.
- [ ] A test or a documented check covers GNU sed behaviour for the bracket expression.
- [ ] No unused or double-computed variable remains in the install-hint code.

## Test plan
- `.venv/bin/python -m pytest -q scripts` passes; mutation: reverting the escaping fails the literal-match test.

## Implementation
- scripts/ui_review_env.sh: `/` removed from REGEX_SPECIAL_CHARACTERS; PW_VENV_DIR now computed only in the venv-bin branch; the bin-directory check uses parameter expansion instead of a second basename call.
- scripts/test_ui_review_env.py: the dotted-path test also asserts that no refusal text is printed; new test for a Python path holding every ERE special character (the count reaches the limit, so the run is refused).
- agents/TESTING.md: note that the escaping must be checked once on a GNU sed host.
- Tests: `.venv/bin/python -m pytest -q scripts` 154 passed. Mutation (git archive copy, twice): no escaping, and a bracket expression without `.`/`+` -> both literal-match tests fail.
- Open question / limit: GNU sed is not installed here (no gsed), so GNU behaviour is covered by a documented check, not run.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test/script only, no product or template change). Findings low and non-blocking; filed as follow-up `tidy-test-hygiene-nits`. Reports (batch-level) in `tasks/done/test-hygiene/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts.
