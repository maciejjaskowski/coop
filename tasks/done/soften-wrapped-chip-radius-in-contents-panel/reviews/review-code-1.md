# Code review 1: soften-wrapped-chip-radius-in-contents-panel (commit 0960446)

Verdict: CHANGES REQUESTED (1 finding, minor).

## Checks per agents/REVIEW_CODE.md
- Comments: none added in code. Template version-history comment (v92) is allowed. OK.
- Magic constants: radius derives from `--toc-chip-line-height` (one CSS variable, 1.25rem). Test constants are named. OK. (Not config.yaml material: it is CSS.)
- agents/ui-inventory.md section 4.5 updated and matches the code. OK.
- agents/coop-api.md and agents/architecture.md flags: no API or flag change. OK.
- XSS: tag text still passes through `escapeHtml(t)`; status label comes from a constant table. No change in escaping. OK.
- Style: `rounded-full` removed from the three chips; no leftover conflict between Tailwind and `.toc-chip`. Other `rounded-full` chips (tasks widget badge, body chips) are nowrap or out of scope.

## Findings
1. Test docstring names the wrong ADR title. `tests/ui/test_0054_wrapped_chip_radius_in_contents_panel.py` line 1 says "ADR 0054 (view utilization of the contents panel)". ADR 0054 is `0054-full-i18n-message-catalog.md` (task front matter agrees). File name and test name use 0054 consistently, so only the docstring text is wrong. Fix the docstring (or, if a better-fitting ADR exists, renumber). Note: no ADR about contents-panel utilization exists in adr/.

## Non-blocking
- Test screenshot directory path is hard-coded to the task folder under tasks/review; it writes into the repo at each run. Acceptable for this repo's task flow.
- Test is red-first and mutation-sensitive at 1440 px (see feature review).
