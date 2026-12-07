# Feature review 1: test-tidy-2

Verdict: APPROVED (2 non-blocking notes)

Verified by mutation in a minimal copy (git archive in a mktemp dir, deleted afterwards); each mutant run twice.

1. Chip labels (514c5f7): OK. The test now covers not_started, queued, in_progress, finished in en and pl. Mutants (pl not_started label, en in_progress label) fail exactly `[not_started-pl]` and `[in_progress-en]`; 16 others pass. Note (non-blocking): the new `assert page.locator(HEADER_SILENT_CHIP).is_visible()` in `test_chip_screenshots_adr_0054` is vacuous, because the `wait_for_selector` just before it already waits for state "visible". It meets the letter of the criterion but proves nothing more; drop it or replace it with a check of the screenshot file or the chip text.
2. Charset and 1440 (84b062e): OK. A second `<meta charset="UTF-8">` fails the new single-marker test (2/2). A bare `1440` in the template fails `test_relative_time_label_has_no_bare_minutes_per_day_product_adr_0054` (2/2).
3. Title placeholder (50b26b0): OK. Replacing the one-pass regex substitution with sequential `str.replace` fails the strengthened test (2/2; the literal-title test fails too). The test now has positive-count guards.
4. Collapse transition wait (2276813): meets the criterion in form, weak in substance. The implementer is right that it cannot be mutation-tested. Note (non-blocking): `getAnimations().length === 0` can be true right after the click, before the browser starts the transition, so the wait may return at once and does not prove the end of the transition. The `assert is_visible()` stays non-retrying. A sturdier option is `page.wait_for_selector(LEFT_PANE, state="visible")` plus a `wait_for_function` on width > 0. Acceptable as a P2 hardening; I did not run the 5x load test.
5. Resize tests (5e5f8ed): OK. With `addEventListener("resize"` renamed to `"resize-off"` in index.html, exactly 4 tests of the file fail (the 3 rewritten ones plus the collapse test), 8 pass; same result in 2 runs. The removed test's behaviour is kept inside its replacement.

Scope: tests and task files only; no product code changed. The 2 scripts failures from the stale CSV are known and were not examined.
