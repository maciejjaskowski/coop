# Code review round 2: escape-tag-chips-in-section-header

Diff reviewed: `git diff 59b3646 0bd55cd`. Verdict: **APPROVED**

## Round 1 findings
| Finding | Status |
|---|---|
| ui-inventory bullet in wrong section | Fixed. Bullet is now in section 9 Tags (after the `tagChips()` bullet) and mentions `data-tag-chip`. Removed from the tab section. |
| Test selector tied to Tailwind classes / "Seen by" | Fixed. `CHIPS = "#columns [data-tag-chip]"`. |
| Fixed 500 ms wait | Fixed. Double `requestAnimationFrame` evaluate. |
| Duplicated tag-editor locator | Fixed. `TAG_EDITOR_INPUT` constant, one `editor_input` locator. |

## Extra checks
- `data-tag-chip` is a static boolean attribute in the template literal. No hostile data reaches it. Pending chips go through `tagChips`, so they carry it too.
- Changelog v62 line is accurate (escape + static `data-tag-chip` that tests select on).
- Mutation check (temp copy under /tmp/claude, worktree untouched): `${escapeHtml(t)}` replaced by `${t}`. Both tests fail on the intended assertion: `AssertionError: __pwn_chip_img` (`assert 1 is None`). No timeout, no selector error. The 34 s run time was NOT from the mutation (it ran 5.3 s).
- Follow-up tasks: all three have valid yaml; `ui_principle` values are `View Utilization`, `No surprises`, `View Utilization`, all in use elsewhere in tasks/todo and defined in `agents/REVIEW_UI.md`. All three rows are in `tasks/prioritized.csv` (ends with newline).
- Backend: `.venv/bin/python -m pytest -q -p no:tach` gives 308 passed, 1 skipped.

## Flakiness (non-blocking)
UI file run 21 times: 19 full passes. Two runs had 1 failure at ~34 s: `Page.goto: Timeout 30000ms exceeded ... waiting until "load"` inside `seed_tags`. Cause: the template loads CDN scripts (tailwind, d3, marked) and `goto` waits for the `load` event; the CDN is slow or hangs behind the proxy. Not the double-rAF wait (it never failed there) and not this change; every UI test uses the same `page.goto`. The implementer's earlier 34 s run was probably this same flake, not a timeout in the escape check.
Optional follow-up: `page.goto(..., wait_until="domcontentloaded")` across UI tests, or serve CDN assets locally. Not required for this task.

## Other
- No code comments added; no magic values beyond named constants. No coop-api.md or architecture flag changes needed (render-only).
- Test file name `test_0051_hostile_tags.py` matches ADR 0051.
