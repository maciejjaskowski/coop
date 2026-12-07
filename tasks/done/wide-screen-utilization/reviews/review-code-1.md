# Code review 1: wide-screen-utilization (commit 901701f)

Rules: agents/REVIEW_CODE.md. Diff: `_template/doc.html`, `agents/ui-inventory.md`, `tests/ui/test_wide_screen_utilization.py`.

## Checks
- Comments in code: none added in the test file or in CSS/JS. The only new prose is the template version-history entry v66, which follows the existing version-log convention in the file header (not a code comment). The older line "widened ... to max-w-6xl" in the v17 entry is history and stays true for that version. OK.
- Magic constants: CSS uses a named variable `--reading-line-max: 100ch`. Test file names its limits (`MIN_USED_WIDTH_RATIO`, `MAX_OUTER_GUTTER_PX`, `MAX_READING_LINE_CHARS`, ...). Two remaining literals, see findings 1 and 2. The 100ch value is a presentation constant of the template (static HTML, no config.yaml read path), acceptable as a CSS custom property.
- agents/coop-api.md: no API change in this commit, in sync.
- agents/architecture.md implementation flags: no flag touched, in sync.
- agents/ui-inventory.md: add-column description and fixed-width paragraph updated and match the code (ids, toolbar placement, 100ch). OK. No other stale mention of "flanking" or side gutters found.
- XSS pattern: no new `innerHTML` or data interpolation. Buttons are static markup. OK.
- Test file name: no ADR for this task (adr: none), name `test_wide_screen_utilization.py` matches the task name. OK.
- Template version: v66 (merge agent renumbers, ignored per instruction).
- Tests: backend `.venv/bin/python -m pytest -q -p no:tach` (sandbox off): 321 passed, 1 skipped.

## Findings (minor, not blocking)
1. `tests/ui/test_wide_screen_utilization.py`, `test_add_column_buttons_take_no_side_gutter`: literal `24` twice (`box["height"] >= 24 and box["width"] >= 24`). Name it, e.g. `MIN_DESKTOP_TARGET_PX = 24`.
2. Same file, `PROSE_CHARS_PER_LINE_JS`: literals `100ch` and `* 100` duplicate `MAX_READING_LINE_CHARS`. Pass the constant into `page.evaluate` as an argument.

Verdict: APPROVED
