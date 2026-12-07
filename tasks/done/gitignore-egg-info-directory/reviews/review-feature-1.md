# Feature review 1: gitignore-egg-info-directory (commit 08f79f8)

## Acceptance criteria
- `.gitignore` lists `*.egg-info/`: MET. Line 8 of `.gitignore`; it is the only code change.
- `git status` in a fresh worktree after `pip install -e .` shows no egg-info directory: MET by simulation. A real install was not run. The pattern is unanchored, so it matches `src/interactive_docs.egg-info/` at any depth.

## Test plan
- Simulated `src/interactive_docs.egg-info/PKG-INFO` in a `git archive` temp copy (fresh `git init`). `git check-ignore -v` returned `.gitignore:8:*.egg-info/`. `git add -A -n` listed no file under the egg-info directory (only the task file name contains the text "egg-info").
- `pytest -q -p no:tach --ignore=tests/ui`: 370 passed.
- No egg-info path is tracked (`git ls-files`).

## Scope
Diff is one line in `.gitignore` plus the task file move to review with an Implementation section. The Implementation section states the simulation limit honestly. UI review: N/A.

APPROVED
