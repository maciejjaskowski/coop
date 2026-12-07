# Feature review, round 2: ui-review-env-script (commit 78512dc)

Verdict: APPROVED

UI review: N/A (no markup change).

## Evidence (sandbox off)
- `scripts/ui_review_env.sh run tests/ui/test_style_404_page_for_unknown_doc_slug.py -rs`: 1 passed, exit 0. The anchored pattern still matches the real `exec` command line.
- `pytest -q -p no:tach --ignore=tests/ui`: 445 passed.
- `pytest -q -p no:tach scripts`: 127 passed.
- With sandbox on, `test_free_port_prints_a_bindable_port` fails and 7 backend tests fail. This is sandbox only (as in round 1).

## Round-1 findings
- Must 1 (pgrep cannot list): FIXED. Exit 2 or more fails with "run with the sandbox off". Test `test_run_fails_when_processes_cannot_be_listed`. Documented in TESTING.md.
- Must 2 (over-count): FIXED. `RUN_PATTERN` is `^${PW_PYTHON} -m pytest -m ui`. Test `test_run_does_not_count_wrapper_shells`.
- Should 1 (race): FIXED by documentation ("advisory") in `--help` and TESTING.md.
- Should 2 (sibling layout, dangling link): FIXED. Documented. Missing base `.venv` fails before `git worktree add`. Test added.
- Should 3 (task name): FIXED. Regex check, exit 2, test.
- Nit 1 (`-m ui` always added): FIXED in docs.

## Must
None.

## Should
None.

## Nit
1. `PW_VENV_DIR` install hint (`dirname dirname`) is wrong only for a custom `UI_REVIEW_PW_PYTHON` outside a venv layout. Judged acceptable: default is correct, hint only. No change needed.
