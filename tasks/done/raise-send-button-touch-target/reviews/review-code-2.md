# Code review 2: raise-send-button-touch-target (commit 894d871)

Verdict: CHANGES REQUESTED (one small test gap and one doc wording gap; no blocker in the code)

## Checks run
- UI file `tests/ui/test_send_button_layout.py`: 7 passed.
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 321 passed, 1 skipped.
- Mutation check (temp copy, worktree untouched):
  - Remove both `max-md:` classes: 2 tests fail (375 px and 767 px). Good.
  - `max-md` -> `max-sm` (639 px): the 767 px test fails. Good.
  - `max-md` -> `max-lg` (1023 px): ALL 7 PASS. Survives. See new finding 1.

## Round 1 findings
1. 768 literal: FIXED. `@media` rule and `.send-button` CSS gone. `max-md:min-h-[var(--touch-target-phone)]` and `max-md:min-w-[...]` are on the button.
2. CSS placement: FIXED. `:root { --touch-target-phone: 44px; }` is now after `.evidence-inert`.
3. Test gaps:
   - Boundary: FIXED on the phone side (767 px test). Wide side only partly, see new finding 1.
   - Always-true width assertion: dropped; height only. Fine.
   - Float equality: FIXED, `abs(h - box_height) < SUBPIXEL_TOLERANCE_PX`.
   - File name: FIXED, `test_send_button_layout.py`.

## New findings
1. (minor) The wide-side test cannot detect a too-wide breakpoint. Button and comment box share one flex row with default stretch, so when the button grows to 44 px the box grows too, and `abs(h - box_height)` stays under 1. Mutation `max-lg` survives at 768 px. Fix: at 768 and 1280 px assert the height is below `TOUCH_TARGET_PHONE_PX` (or assert computed `min-height` is `0px`). The "follows the comment box" check is then redundant.
2. (minor, doc) `agents/REVIEW_UI.md` line 72 still says "touch widths (<= 768 px)". Code, template v66 note and `agents/ui-inventory.md` say "below 768 px (max-width 767 px)". Change REVIEW_UI.md to "< 768 px", or record the 1 px difference as accepted in the task file.

## Passed
- No comments added in Python or CSS. Template change is text in the existing changelog comment block (v66, header 65 -> 66).
- No magic constants: `--touch-target-phone` is a named var. All test constants are named (`TOUCH_TARGET_PHONE_PX`, `LAST_PHONE_WIDTH`, `FIRST_WIDE_WIDTH`, `DESKTOP_WIDTH`, `VIEWPORT_HEIGHT`, `SUBPIXEL_TOLERANCE_PX` = 1, used as `< 1`).
- `agents/coop-api.md` and `agents/architecture.md` flags: no API or flag change.
- Test file names versus ADRs: `adr: none`, nothing required.
- Scope: only template, `agents/ui-inventory.md`, test file, and task/screenshot moves.
