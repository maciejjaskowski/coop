# Feature review, round 1: ui-review-env-script (commit b8f43a7)

Verdict: CHANGES REQUESTED

UI review: N/A (no markup change).

## Evidence
- `scripts/ui_review_env.sh check` (sandbox off): exit 0, "bundled chromium missing; chrome channel works".
- `scripts/ui_review_env.sh run tests/ui/test_style_404_page_for_unknown_doc_slug.py -rs` (sandbox off): 1 passed, exit 0.
- `.venv/bin/python -m pytest -q scripts`: 10 pass with sandbox off. With sandbox on, 1 fails (sandbox hides processes; see must 1).
- `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 445 passed with sandbox off (7 failures with sandbox on; sandbox only, unrelated).
- All acceptance criteria are met in form. Docs exist in `agents/TESTING.md`, `REVIEW_UI.md`, `REVIEW_CODE.md`. The one-command run removes the main cause of "reviewer cannot run Playwright".

## Must
1. The run limit fails silently when `pgrep` cannot list processes. `count_running_ui_runs` uses `pgrep ... || true`. In the sandbox `pgrep` prints "Cannot get process list" and exits non-zero. The count becomes 0 and the limit is bypassed with no message. Reproduced (the limit test fails with sandbox on). Separate pgrep exit 1 (no match, count 0) from exit 2 or higher (cannot list): fail with "run with the sandbox off".
2. The pattern over-counts. `-m pytest .*-m ui` also matches wrapper shells. Measured now: `ps` shows 5 real `/tmp/claude/pw/bin/python -m pytest -m ui ...` runs, but `pgrep -f` counts 9, because each harness `zsh -c "... python -m pytest -m ui ..."` wrapper matches too. Effect: 2 real runs count as 4 and a third is refused although the limit is 3. Count only processes whose command starts with the Playwright python (anchor `^${PW_PYTHON} -m pytest -m ui`). Add a test where the fake pgrep output includes a wrapper line.

## Should
1. Race at start: two scripts can both see count 2 and both start (check and `exec` are not atomic). Acceptable for an advisory limit, but TESTING.md must say "advisory". Better: a `mkdir`-based slot directory.
2. `new-worktree` assumes the sibling path (`dirname(root)/<task>`) and a sibling `upgrade` worktree. True in this layout (`coop-worktrees/<name>`). Document it in `--help` and TESTING.md, and fail clearly if the `.venv` link target is missing (today it creates a dangling symlink).
3. Reject a `<task>` that contains `/` or spaces.

## Nit
1. `run` always adds `-m ui`; say so in the docs.

## Known limits judged
- pgrep over-count: NOT acceptable (must 2), real and measured.
- Race at start: acceptable if documented (should 1).
- Sibling-path assumption: acceptable if documented and the link target is checked (should 2).
