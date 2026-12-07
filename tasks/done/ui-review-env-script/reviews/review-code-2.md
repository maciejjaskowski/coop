# Code review, round 2: ui-review-env-script (commit 78512dc)

Verdict: APPROVED

## Checks
- No comments in the script; `set -euo pipefail`; named constants with env override: pass.
- `agents/TESTING.md` matches the code: pass. `agents/coop-api.md`, `agents/architecture.md`: not affected.
- Tests (sandbox off): 445 backend pass; 127 in `scripts` pass. Live `run` of the 404 UI test: pass.
- Mutation on `git archive` copy under `$TMPDIR`: `-b task/${task}` to `-b ${task}` is now KILLED (branch assertion fails). The `-ge` to `-gt` mutation was not re-run: loop code unchanged since round 1, where it was killed.

## Round-1 findings
- Must 1, Must 2: FIXED.
- Should 1 (branch and base assertion): FIXED.
- Should 2 (check, probe fails): FIXED.
- Should 3 (missing `.venv`, array): FIXED.
- Should 4 (hidden `cd`): FIXED (`enter_worktree_root`).
- Should 5 (validate task, link target): FIXED.
- Should 6 (test docstring): FIXED.
- Nit 1 (exit 2 for usage): FIXED (`fail_usage`).
- Nit 2 (`PW_VENV_DIR`): unfixed; acceptable (hint only).

## Must
None.

## Should
None.

## Nit
1. `RUN_PATTERN` embeds `PW_PYTHON` in a regex unescaped (`.` matches any char). Harmless; `UI_REVIEW_RUN_PATTERN` override exists. Optional.
