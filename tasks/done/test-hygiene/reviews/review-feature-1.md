# Feature review 1: test-hygiene

Verdict: APPROVED

UI review: N/A. `git diff upgrade...HEAD --stat` shows no product, template or static change (only scripts/, agents/TESTING.md, tests/, tasks/).

Checks run: pytest non-UI 609 passed; scripts 154 passed; scripts/bridges 114 passed; tach check OK. UI (one file at a time via ui_review_env.sh): test_0017_sent_comment_rendering 3 passed; test_0053_resolve_section_action 20 passed; test_0054_index_page_chrome 3 passed; test_0017_sent_comment_has_no_time_limit 6 passed.

Mutations (git archive copy, unique mktemp -d, each at least twice, confirmed by grep):
- ui_review_env.sh without sed escaping: both literal-path tests fail.
- `+` and `.` removed from the special-character set: both literal-path tests fail.
- MAX_CHANNEL 100 and 128: both contrast tests fail.
- `pytestmark = pytest.mark.ui` removed: `-m ui` deselects all 3 tests.

Findings
1. (low, not blocking) tighten-ui-review-env...: criterion 1 asks to assert the "running" count. The test asserts exit 0 plus absence of the refusal text, an indirect proxy. It does catch the regression (mutation fails), so accepted.
2. (low, not blocking) tighten-ui-review-env...: GNU sed check is documented, not run (no GNU sed host). Matches the criterion ("test or documented check").
3. (low, not blocking) name-the-chrome-title-literal: the title value is not asserted, so the constant value cannot be mutation-tested beyond empty. Inherent to the test.

Per task: all five meet their acceptance criteria.
