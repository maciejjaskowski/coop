---
ui_principle: Readability
adr: []
findings: []
severity: low
---

# Fix two nits in scripts/ui_review_env.sh

## Problem
1. The PW_VENV_DIR install hint (dirname dirname) is wrong for a custom UI_REVIEW_PW_PYTHON outside a venv layout.
2. RUN_PATTERN embeds PW_PYTHON in a regex without escaping the dot, so the dot matches any character (override UI_REVIEW_RUN_PATTERN exists).

## Acceptance criteria
- [ ] The hint is correct for a custom path, or says it is only a guess.
- [ ] RUN_PATTERN escapes regex characters of PW_PYTHON.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `scripts/ui_review_env.sh`: RUN_PATTERN now uses `PW_PYTHON_PATTERN`, `PW_PYTHON` with regex special characters backslash-escaped (sed over `REGEX_SPECIAL_CHARACTERS`). `UI_REVIEW_RUN_PATTERN` override unchanged.
- Install hint: the `python3 -m venv` line is printed only when `PW_PYTHON` sits in a directory named `bin`. Otherwise the hint says no venv path is guessed and gives `${PW_PYTHON} -m pip install playwright` and `-m playwright install chromium`. Pip and playwright commands now use `PW_PYTHON` in both cases.
- Tests in `scripts/test_ui_review_env.py` (3 new): hint for custom path, hint for venv path, literal match of a dotted path. The custom-path and dotted-path tests fail on the old script.
- Tests run: `pytest -q -p no:tach --ignore=tests/ui` 450 passed; `pytest -q scripts` 135 passed; `pytest -q scripts/bridges` 96 passed.
- Open questions: none.
- Limits: escaping targets pgrep ERE; the venv guess depends on the dir name `bin` (Windows `Scripts` is not handled).

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (shell script and its test). Reports in `tasks/done/fix-ui-review-env-script-nits/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version bump.
Non-blocking follow-ups from the reviews:
- The literal-match test only asserts exit code 0; add a second assertion on the "running" count.
- `/` is escaped in `PW_PYTHON_PATTERN` although not special in ERE (harmless).
- The sed bracket expression was verified on macOS (BSD sed) only, not GNU sed.
- `PW_BIN_DIR` is computed and then `basename` is taken again; `PW_VENV_DIR` is computed even when unused.
- The `bin` heuristic ignores the Windows `Scripts` directory.
