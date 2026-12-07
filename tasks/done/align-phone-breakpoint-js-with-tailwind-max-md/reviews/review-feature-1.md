# Feature review, round 1: align-phone-breakpoint-js-with-tailwind-max-md (ca619d0)

Verdict: APPROVED

## Acceptance criteria
1. One source of truth for the phone breakpoint: MET. The JS `PHONE_LAYOUT` media query (767 px) is removed. `isPhoneLayout()` reads the computed display of `#phone-layout-probe` (`hidden max-md:block`), so Tailwind `max-md` is the only definition. Also, the new test fails when JS and Tailwind differ (see below).
2. UI test at exactly 767 and 768 px: MET. `test_the_phone_layout_switches_at_the_tailwind_md_breakpoint` is parametrized at 767 (list collapses, toggle 44 px) and 768 (list stays, toggle 16 px).

## Verification (real Chrome)
- Probe display: 375/767 = block, 768/1440 = none. Same in en and pl locales.
- Deep link `/?doc=<slug>` at 375/767 collapses the list on load; at 768 it does not. The probe is read correctly on first load (Tailwind CDN styles are applied before `selectDoc` runs).
- Tests: `tests/ui/test_landing_page_phone_width.py` 8 passed. `tests/ui/test_toolbar_button_touch_targets.py` 21 passed. No other test file touches `isPhoneLayout`.
- Drift guard mutation (git archive copy in $TMPDIR, worktree untouched): JS = `matchMedia("(max-width: 700px)")` -> the 767 case FAILS. `(max-width: 800px)` -> the 768 case FAILS. `(max-width: 767px)` -> 8 passed (equal to Tailwind, correct). The guard works in both directions, so the "already green before the fix" note is acceptable.

## Non-blocking notes
1. Resize across the boundary: `isPhoneLayout()` is read only in `selectDoc`. Resizing 1280 -> 767 does not collapse the list until a thread is opened; resizing 768 after a collapse does not re-open it. This is the same behaviour as the old `matchMedia(...).matches` call, so it is not a regression.
2. The three `@media (max-width: 768px)` rules in `_template/doc.html` are the known deferred 768 issue (task align-touch-targets-with-768-rule).
