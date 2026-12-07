---
adr: []
---

# Script for the UI review environment

## Problem
Playwright lives only in `/tmp/claude/pw` (a venv outside the repo). The worktree `.venv` lacks it. Reviewers and implementers must type a long `PYTHONPATH=... /tmp/claude/pw/bin/python -m pytest -m ui <file> -rs` command with the sandbox off, one file at a time, at most 3 UI runs system-wide. The recurring result: "reviewer cannot run Playwright". Owner approved a script, HIGH priority, 2026-12-06.

## Acceptance criteria
- [x] `scripts/ui_review_env.sh` is executable, uses `set -euo pipefail` and has no comments.
- [x] `run <pytest args>` runs UI tests of the current worktree with the exact PYTHONPATH and the `/tmp/claude/pw` python.
- [x] `run` refuses to start while 3 UI pytest runs are running (`pgrep -f`); it waits and retries until a timeout set in one named variable.
- [x] `python <script>` uses the same environment for ad-hoc Playwright scripts.
- [x] `free-port` prints a free local port.
- [x] `check` verifies that playwright imports and chromium launches; if not, it prints the one-time install commands and installs nothing.
- [x] `new-worktree <task>` adds an absolute-path worktree on `task/<task>` from `upgrade` and links `.venv`.
- [x] `--help` prints the usage from constants in the script.
- [x] `agents/TESTING.md` has a section "UI test environment"; `agents/REVIEW_UI.md` and `agents/REVIEW_CODE.md` point to the script.

## Test plan
- `scripts/test_ui_review_env.py` (no browser): `--help`, `free-port`, run-limit logic with a fake `pgrep` and a fake python, timeout, `new-worktree` in a temporary git repo.
- Manual: `check`, then `run` on one small UI test file.

## Implementation
- `scripts/ui_review_env.sh`: subcommands `run`, `python`, `free-port`, `check`, `new-worktree`, `--help`; limits and timeouts are environment variables with defaults (`UI_REVIEW_MAX_RUNS=3`, `UI_REVIEW_WAIT_TIMEOUT_SECONDS=600`).
- `check` mirrors the `browser` fixture: bundled chromium, else the Chrome channel. On this machine bundled chromium 1255 is missing and Chrome works.
- `scripts/test_ui_review_env.py`: 10 tests, no browser (fake `pgrep` and fake python on `PATH`, temporary git repo for `new-worktree`).
- Docs: `agents/TESTING.md` "UI test environment"; hints in `agents/REVIEW_UI.md` and `agents/REVIEW_CODE.md`. `agents/dev-practices.md` is not affected.
- Manual proof: `check` passed (Chrome channel); `run tests/ui/test_style_404_page_for_unknown_doc_slug.py -rs` gave 1 passed.

### Rework round 1
- Run count: `pgrep` exit 1 gives 0 runs; exit 2 or higher fails with "run with the sandbox off". Pattern is anchored: `^<PW_PYTHON> -m pytest -m ui`, so `zsh -c` wrapper shells are not counted.
- `new-worktree`: rejects names with characters outside `[A-Za-z0-9._-]` (exit 2), fails when the sibling `upgrade/.venv` is missing, documents the sibling-path assumption. Usage errors exit 2.
- Missing `.venv` site-packages fails clearly; `cd` moved to `enter_worktree_root`.
- Docs: `agents/TESTING.md` says the limit is advisory, `-m ui` is forced, sibling layout.
- Tests: `scripts/test_ui_review_env.py` now 16 tests (fake pgrep filters by pattern; new tests: wrapper lines, pgrep failure, missing venv, probe failure, bad task names, missing base venv, branch name and base commit asserted).
- Results: `-q scripts` 127 passed, backend 445 passed, live `run tests/ui/test_style_404_page_for_unknown_doc_slug.py -rs` 1 passed.

## Review
Round 1: feature and code CHANGES REQUESTED (findings reworked). Round 2: feature APPROVED, code APPROVED, UI N/A (scripts only). Reports in `tasks/done/ui-review-env-script/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts (no template change). Backend 448 passed, scripts 132 passed, scripts/bridges 96 passed. No UI tests (scripts only).
Non-blocking follow-ups filed in `tasks/todo/`: the `PW_VENV_DIR` install hint is wrong for a custom `UI_REVIEW_PW_PYTHON` outside a venv layout; `RUN_PATTERN` embeds `PW_PYTHON` in a regex without escaping the dot.
