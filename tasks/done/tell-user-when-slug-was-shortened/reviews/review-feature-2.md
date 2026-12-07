# Feature review, round 2: tell-user-when-slug-was-shortened (rework c7c1475)

Backend `353 passed, 1 skipped`. UI file: `5 passed`.

## Round 1 findings
1. Hide on next fitting title: `test_notice_hides_on_the_next_fitting_title` added. Non-vacuous: with both hide paths removed it FAILS. FIXED.
2. Hide at start of submit handler: `noticeEl.classList.add("hidden")` added (`index.html:347`). Code is correct. But NO test guards it (see below). NOT FULLY FIXED.

## Mutation checks (git archive copy in `$TMPDIR`, removed after)
- Remove `break-all`: `test_long_single_word_slug_does_not_overflow_the_notice` FAILED. Caught.
- Remove `role="status"`: `test_notice_is_a_polite_status_region` FAILED. Caught.
- `showSlugNotice` never hides (`remove("hidden")`): `test_short_title_shows_no_notice` FAILED. Caught.
- Remove the submit-time hide only: all 5 UI tests PASSED. NOT caught.
- Remove both hide paths: 2 tests FAILED. Caught.

## Findings
1. The submit-time hide has no guard test. The task note says "removing ... both hide paths fails a test", which is true only for removing both together. The stated purpose of the line (a failed create must not leave the old notice beside the new error) is not tested. Add a UI test: create a long title (notice shows), then submit a create that fails (for example, route `POST /api/docs` to a 4xx with `page.route`), and assert the notice has class `hidden`.

Verdict: CHANGES REQUESTED
