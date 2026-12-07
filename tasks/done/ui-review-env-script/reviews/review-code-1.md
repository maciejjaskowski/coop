# Code review, round 1: ui-review-env-script (commit b8f43a7)

Verdict: CHANGES REQUESTED

## Checks
- No comments in `scripts/ui_review_env.sh`: pass (shebang only).
- `set -euo pipefail` and executable bit (0755): pass.
- Constants: limits, timeouts, patterns, probes, texts are named variables with env override: pass. (The config.yaml rule does not fit a dev script; env vars fit.)
- `agents/coop-api.md`, `agents/architecture.md`: not affected. `agents/TESTING.md` matches the code (subcommands, variable names, defaults 3 and 600).
- Tests: 10 pass with sandbox off; 445 backend tests pass.
- Mutation checks on `git archive` copy under `$TMPDIR`:
  - `-ge` to `-gt` in the limit loop: killed (2 tests fail).
  - `-b task/${task}` to `-b ${task}` in `new-worktree`: NOT killed (all pass). Gap.

## Must
1. Silent bypass of the limit when `pgrep` cannot list processes (`|| true` hides exit 2+) in `count_running_ui_runs`. See feature review must 1.
2. `RUN_PATTERN` over-counts (wrapper shells match; measured 9 for 5 real runs). See feature review must 2. Add a test that fails on the over-count.

## Should
1. Assert in the `new-worktree` test that the branch is `task/demo` and starts from `upgrade`.
2. No test for `check` when the browser probe fails (fake python exiting 1 on `-c`): assert install commands in stderr and that nothing is installed.
3. `export_playwright_environment`: `echo "$root"/.venv/lib/python*/site-packages` yields a literal `python*` path when `.venv` is missing, and splits on spaces. Fail with a clear message; use an array.
4. `export_playwright_environment` also does `cd "$root"`: a hidden side effect behind an "export" name. Split or rename.
5. `new-worktree`: validate `<task>`; check the link target exists (dangling symlink otherwise).
6. The test module docstring repeats TESTING.md; shorten to one line.

## Nit
1. Usage errors exit 1; exit 2 is the convention.
2. `PW_VENV_DIR` (`dirname dirname`) is wrong for a custom `UI_REVIEW_PW_PYTHON` outside a venv layout (only the install hint is affected).

## Known limits judged
- pgrep over-count: must fix.
- Race at start: advisory limit, document it.
- Sibling-path assumption: document and validate the link target.
