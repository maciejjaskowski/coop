# Code review, round 2: show-failed-save-message-for-resolve-toggle

Commit 06b705d against `agents/REVIEW_CODE.md`.

- Comments: no new comment in JS or Python. The `v73` line is the template's mandated version history (v73 = v72 + 1). OK.
- Constants: `RESOLVE_SAVE_FAILED_SUFFIX` is the single source in `doc.html`; the test reads it with `page.evaluate("RESOLVE_SAVE_FAILED_SUFFIX")` and does not repeat the text. Round 1 finding 1 fixed. Round 1 findings 2 (`_, ids`) and 3 (`wait_for_save_error`, `fail_saves` helpers) fixed.
- Magic values: the toast has no timeout. Its CSS values are Tailwind utility classes (`bottom-4 left-4 right-4 sm:max-w-xl z-50`), same style as the other fixed element `#offline-banner` (z-50). Test constants are named (`MANY_SECTIONS`, `FAILING_SECTION_INDEX`, `VIEWPORT_HEIGHT`, `VIEWPORT_WIDTHS`, `POLL_WAIT_MS`). Minor: the `z-50` is shared with the offline banner; fine.
- Safety: `textContent`, no `innerHTML`; hostile title test passes.
- `agents/ui-inventory.md` updated and matches the code (fixed box, 14 px, pointer-events-none, no layout shift). `agents/coop-api.md` and `agents/architecture.md`: no API or flag change, in sync.
- Test file and names still match ADR 0053 (`_adr_0053`).
- Minor, optional: test `test_failed_save_message_is_in_the_viewport...` uses `bounding_box` of the fixed box only; it does not assert that the toast does not hide a control. Accepted.
- Mutation check: see feature review (both mutations caught).
- Tests: UI file 20 passed.

Verdict: APPROVED
