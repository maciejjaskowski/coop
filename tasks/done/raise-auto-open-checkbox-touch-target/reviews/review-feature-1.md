# Feature review 1: raise-auto-open-checkbox-touch-target (ff40946)

## Acceptance criteria
- At 375 px label + checkbox hit area >= 44x44: MET. `#auto-open-on-reply-label` has the two `max-md` touch-target classes. Test `test_label_and_checkbox_form_a_phone_touch_target[375, 767]` passes. A click on the label corner toggles the checkbox (passes).
- 768+ layouts unchanged or justified: MET. Label stays 24 px high at 768 and 1440 (tests pass). Before/after screenshots at 375/768/1440 are in `screenshots/`.

## Test plan
- Planned UI test (375x800, box >= 44x44): present and passing (6 passed, run on the worktree).
- Mutation on a `git archive` copy under $TMPDIR (max-md classes removed): the 375 and 767 tests fail (2 failed, 4 passed). New tests catch the regression.
- No horizontal overflow at 375: test passes.
- Backend suite not re-run by me; task file reports 370 passed. Change touches only template/docs/tests.

## Notes (non-blocking)
- The 16 px checkbox itself does not grow; the label is the hit area. This matches the AC wording ("checkbox and its label").
- Exactly 768 px keeps desktop size: owner-pending, known.
- Template v84 vs v83 on upgrade: merge agent renumbers.

1. No blocking findings.

APPROVED
