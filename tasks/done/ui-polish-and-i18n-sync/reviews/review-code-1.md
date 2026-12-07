# Code review 1 - ui-polish-and-i18n-sync

Verdict: APPROVED

Checks per agents/REVIEW_CODE.md: no new code comments (only the allowed template history entry, <= 100 columns); no magic constants in template (`INSTRUCTION_LIMIT_HINT_ID`) or tests (named constants for contrast, widths); coop-api.md and architecture.md not affected; ui-inventory.md in sync; test names carry `test_0056_` in the 0056 file; no new t() keys; no new innerHTML (`instrElement` sets text safely), so no XSS change.

Non-blocking findings:
1. tests/ui/test_0056_agent_instructions_editor.py: `"instr-limit-hint"` is hardcoded in the describedby assertion while `LIMIT_HINT = "#instr-limit-hint"` exists. Derive the id once (e.g. `LIMIT_HINT_ID`).
2. `fill_variants_to_the_limit` is new, but the older limit tests still build the same variant list inline. Reuse the helper there.
3. `CONTRAST_SCRIPT` holds the WCAG sRGB numbers (0.03928, 12.92, 2.4) inline in a JS string. Standard constants; acceptable, but a shared helper would avoid copies later.
4. Untracked `tests/ui/test_tmp_review_ui1.py` exists in the worktree; not from these commits (another reviewer's scratch). Make sure it is not committed.

Verification: see review-feature-1.md.
