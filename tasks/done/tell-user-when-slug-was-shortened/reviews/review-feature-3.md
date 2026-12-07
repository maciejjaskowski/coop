# Feature review, round 3: tell-user-when-slug-was-shortened (rework 7886ad6)

Only `tests/ui/test_tell_user_when_slug_was_shortened.py` changed (new test + constant `FAILED_CREATE_STATUS`).
UI file at 7886ad6: `6 passed`.

## Round 2 finding
Submit-time hide had no guard test. Now guarded by `test_failed_create_hides_the_previous_notice`. FIXED.

## Mutation check (git archive copy in `$TMPDIR`, removed after)
Removed only `noticeEl.classList.add("hidden")` in the submit handler (`index.html:347`).
Result: `1 failed, 5 passed`. Failed test: `test_failed_create_hides_the_previous_notice` (`assert 0 == 1`). Other tests pass. The test is non-vacuous.

## Test style
- No comments in the test file.
- Named constants used (`FAILED_CREATE_STATUS`, `NOTICE`, `NOTICE_TIMEOUT_MS`, `OVERLONG_TITLE_LENGTH`).
- The test waits for the error element before it asserts, so it is not racy. The inline `page.route` lambda matches the style of other UI tests.

## Findings
None.

Verdict: APPROVED
