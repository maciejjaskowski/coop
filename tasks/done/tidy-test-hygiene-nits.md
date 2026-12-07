---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Tidy test-hygiene nits

## Problem
Non-blocking findings from the review of the test-hygiene batch. All are robustness or style nits in `scripts/test_ui_review_env.py`, `scripts/ui_review_env.sh` and four files in `tests/ui/`.

## Acceptance criteria
- [ ] The tighten-ui-review-env test asserts the "running" count, not only exit 0 and the absence of the refusal text.
- [ ] The GNU sed escape check is run once on a GNU sed host (today it is documented, not run).
- [ ] `REFUSAL_TEXT` in `scripts/test_ui_review_env.py` no longer duplicates part of the message in `ui_review_env.sh` (share it or derive it).
- [ ] `PAGE_BACKGROUND_CHANNEL = MAX_CHANNEL` in `tests/ui/test_0017_sent_comment_has_no_time_limit.py` is either a distinct value with its own meaning or removed as a same-value alias.
- [ ] `SAVE_ERROR_TEXT` in `tests/ui/test_0053_resolve_section_action.py` does not depend on the toast's `> span` structure.
- [ ] The value of `CHROME_DOC_TITLE` in `tests/ui/test_0054_index_page_chrome.py` is asserted, not only mutation-testable for an empty value.

## Test plan
- Run each changed test, then mutate the item it guards (twice) and confirm the test fails.
- Run `scripts/ui_review_env.sh` tests on a GNU sed host once.

## Implementation
- `scripts/test_ui_review_env.py`: the literal-pattern test now has one real run plus three lookalike runs and checks the count exactly (limit 2 starts the run, limit 1 refuses). `REFUSAL_TEXT` removed; the tests check the exit code and whether the fake python ran, so no message text is duplicated.
- `tests/ui/test_0017_sent_comment_has_no_time_limit.py`: alias `PAGE_BACKGROUND_CHANNEL` removed; `MAX_CHANNEL` is used.
- `tests/ui/test_0053_resolve_section_action.py`: `SAVE_ERROR_TEXT` removed; the test finds the expected text with `get_by_text(..., exact=True)` inside `#resolve-save-error`, with no `> span` dependency.
- `tests/ui/test_0054_index_page_chrome.py`: the first test asserts that exactly one `a.thread-link` shows `CHROME_DOC_TITLE`.
- Tests run: `scripts/test_ui_review_env.py` (20 passed); the three UI files one at a time (6, 20, 3 passed).
- Mutation: in a `git archive` copy, `PW_PYTHON_PATTERN` set to the unescaped path. Both pattern tests failed (2 failed, 18 passed). No UI mutation run for the 0017, 0053 and 0054 edits.
- NOT DONE: the GNU sed run. This host is macOS with BSD sed and no `gsed`. Needs a GNU sed host (Linux CI or `brew install gnu-sed` and a run with it first in PATH).
- Open question: who runs the GNU sed check, and on which host.

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
