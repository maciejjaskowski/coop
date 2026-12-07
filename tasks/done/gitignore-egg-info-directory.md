---
ui_principle: Repository hygiene
adr: []
findings: []
severity: low
---

# Ignore the egg-info directory in git

## Problem
`src/interactive_docs.egg-info/` is untracked generated output. It shows up in `git status` in every worktree, and a careless `git add -A` could commit it. Seen by the reviewers of `fit-tag-editor-popover-at-375`.

## Acceptance criteria
- [ ] `.gitignore` lists `*.egg-info/`.
- [ ] `git status` in a fresh worktree after `pip install -e .` shows no egg-info directory.

## Test plan
- Create `src/interactive_docs.egg-info/` and run `git status --short`; the directory is not listed.

## Implementation
- Added `*.egg-info/` to `.gitignore`.
- Tests: created `src/interactive_docs.egg-info/PKG-INFO`; `git status --short` did not list it and `git check-ignore -v` matched `.gitignore:8`. Then removed it. Full pytest suite run (see commit report).
- Limits: the second acceptance criterion (fresh worktree after `pip install -e .`) was checked by simulating the directory, not by a real install.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no UI change). Reports in `tasks/done/gitignore-egg-info-directory/reviews/`.
Honest notes: the second criterion was verified by simulation only; no real `pip install -e .` was run.
