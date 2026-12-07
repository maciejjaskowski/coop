---
ui_principle: Code quality
adr: []
findings: []
severity: low
---

# Harden the private-use guard

## Problem
`scripts/check_no_cross_module_private_use.py` (a pre-commit hook; tests in `scripts/test_check_no_cross_module_private_use.py`) misses some cross-module private use: chained access (`interactive_docs.storage._x`), relative imports (`from .storage import _x`), and files under `scripts/`.

## Acceptance criteria
- [x] The guard script fails on chained attribute access to a private name of another module.
- [x] The guard script fails on relative imports of a private name.
- [x] The guard script scans `scripts/` for private use of `interactive_docs` modules.
- [x] Each case has a small failing sample proving the guard catches it.

## Test plan
- Backend suite stays green; `scripts/test_check_no_cross_module_private_use.py` gets one case per gap.

## Notes
- Follow-up of `rename-private-storage-names`.

## Implementation
- `scripts/check_no_cross_module_private_use.py`: the attribute check now resolves the root name of a chain, so `interactive_docs.storage._x` fails. Relative imports of a private name (`from .storage import _x`, `from . import _x`) fail. `scan` takes a third `scripts_dir` and scans `scripts/**/*.py`.
- `scripts/test_check_no_cross_module_private_use.py`: one failing sample per gap (chained access, relative import, bare relative import, `scripts/`, `scripts/` subdirectory). The real tree stays clean.
- `agents/TESTING.md`: the guard section lists the new scope.
- Tests: `.venv/bin/python -m pytest -q -p no:tach scripts/` gives 81 passed.


## Review
Round 1 (commit 5945ef7): feature CHANGES REQUESTED (no test for `from . import storage` then `storage._x`; `main()` wiring of `SCRIPTS_DIR` untested), code APPROVED, UI N/A. Round 2 (rework 51148d7): feature APPROVED. Reports in `tasks/done/harden-private-use-guard-test/reviews/`.
Evidence: guard test file 11 passed; `.venv/bin/python -m pytest -q -p no:tach scripts/` 82 passed, 1 failed in the reviewer run: the unrelated flaky `scripts/bridges/test_daemon.py::test_a_slow_docs_pi_reply_does_not_block_another_docs_reply` (passed 1 of 3 reruns; follow-up `fix-flaky-slow-docs-pi-reply-test`).
Non-blocking gaps: `from .pkg import storage` then `storage._x` and `get()._x` call chains are not caught; `_is_package_import` uses `startswith("interactive_docs")`.
