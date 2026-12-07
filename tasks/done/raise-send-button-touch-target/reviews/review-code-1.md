# Code review 1: raise-send-button-touch-target (commit 6d6abdc)

Verdict: CHANGES REQUESTED (one small issue, rest is clean)

## Checks run
- `.venv/bin/python -m pytest -q -p no:tach`: 321 passed, 1 skipped.
- `tests/ui/*` are SKIPPED in this worktree: `playwright` is not installed in `.venv` (`tests/ui/conftest.py` uses `importorskip`). The two new tests were NOT executed by me. The mutation check could not run for the same reason. Static analysis below only. The author claims the test fails without the fix (height 38); that is plausible but unverified here.

## Findings

1. Magic constant: the `768px` literal in `_template/doc.html` line 666 (`@media (max-width: 768px)`). It is the only `@media` rule in the template. The template already has a convention for breakpoints: Tailwind variants plus a named CSS var, for example line 2279 `max-lg:!max-h-[var(--pinned-note-narrow-max-height)]`. Proposed fix: drop the custom `@media` rule and the `.send-button` CSS. Put the classes on the button: `max-md:min-h-[var(--touch-target-phone)] max-md:min-w-[var(--touch-target-phone)]`. Tailwind `md` is 768px, so the breakpoint then lives in one place (Tailwind), like `lg`/`xl` elsewhere. Caveat to check: Tailwind v3 `max-md` is `max-width: 767px`, so 768 px exactly is unchanged. REVIEW_UI.md says "<= 768 px". Either accept this 1 px difference and update the changelog and ui-inventory wording to "below 768 px", or keep the `@media` rule and name the breakpoint in a comment-free way (the CSS var cannot be used in a media query). The author's note in the task file explains why the literal exists; I judge the Tailwind variant better because a precedent exists.
2. Placement (minor): the new `:root` + `@media` lines sit between `.evidence-link` and `.evidence-inert`, which splits the evidence rules. Move them after `.evidence-inert`.
3. Test quality (minor, not blocking):
   - `test_every_send_button_is_a_phone_touch_target` only checks 375 px. It does not guard the 768 boundary, so changing the media query to 640 px would pass. Optional: add a check at 768 and at 769 px.
   - The width half of the assertion (`w >= 44`) is always true (66 px natural width), so only the height half has mutation power. Acceptable.
   - `test_send_button_height_follows_the_comment_box_at_desktop_width` uses exact float equality (`h == box_height`). Risk of sub-pixel flakiness. Consider `abs(h - box_height) < 1`.
   - The file name `test_send_button_visible_at_375.py` now holds a 1280 px test. Acceptable, but a name like `test_send_button_layout.py` would match better.
   - `TOUCH_TARGET_PHONE_PX = 44` duplicates the template var. Acceptable in a test (it is the spec value).

## Passed
- No code comments added in Python. The template change adds text only inside the existing changelog comment block, in the v65 style (v66 entry, version header bumped 65 -> 66). OK.
- `--touch-target-phone` is a named var, not a bare 44.
- Docs: `agents/ui-inventory.md` Commenting section documents `.send-button`, 44 px, template v66, and the unchanged 66x38 desktop size. In sync. `agents/coop-api.md` and `agents/architecture.md` flags: no API or flag change, so no update needed.
- Test file names versus ADR numbers: `adr: none`, so no ADR-named test needed.
- Scope: `tasks/` files and screenshots moved as the workflow expects.
