# Feature review 1: fix-landing-page-horizontal-scroll-at-375

Commit 61b6931.

## Acceptance criteria
1. At 375 px scrollWidth equals clientWidth: MET. Test passes (3 passed). Mutation check (git archive copy in $TMPDIR, index.html reverted to HEAD~1) makes the 375 px test fail; the two wide tests still pass. The test asserts `scroll <= client`, a correct form of "equal".
2. Layouts at 768+ unchanged: MET. Tests assert left pane is 384 px at 768 and 1440. `max-w-96` gives the same width as the old `w-96`. Screenshots at 375/768/1280/1440 exist; the 375 one shows a wrapped header and no sideways scroll.

## Test plan
- UI test at 375x800: present, passes, fails on revert.
- Screenshots at 1440, 1280, 768, 375: present.
- Backend: 370 passed.

## 442 px figure
The task file cites 442 px; the implementer saw a different value. Not a problem: it is a pre-fix symptom, no test or criterion depends on it, and the mutation check proves the test detects the overflow.

## Notes
- At 375 px the right pane is squeezed to a thin toggle strip. This is expected phone behavior and out of scope.

## Verdict
1. No blocking findings.

APPROVED
