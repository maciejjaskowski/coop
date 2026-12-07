# Feature review 1: harden-private-use-guard-test (5945ef7)

## Acceptance criteria
1. Chained access fails: met. `interactive_docs.storage._hidden()` is reported (also alias `d.storage._x`, dotted import, `storage.sub._x`).
2. Relative import of a private name fails: met (`from .storage import _x`, `from . import _x`, `from ..storage import _x`).
3. `scripts/` scanned incl. `scripts/bridges/`: met in `scan` (rglob).
4. One failing sample per case: present for all four.

## Evidence
- `.venv/bin/python -m pytest -q -p no:tach scripts/`: 81 passed.
- Real tree: `scripts/check_no_cross_module_private_use.py` exits 0 (no false positives, includes scripts/bridges). `ty check scripts` passes.
- Hook `no-cross-module-private-use` is always_run and calls `main`, so scripts/ is covered by the hook.

## Mutation checks (git-archive temp copy)
| Mutation | Result |
|---|---|
| chain detector reverted to `Name` only | caught (chained test fails) |
| relative import branch removed | caught (2 tests fail) |
| scripts glob removed from `scan` | caught (2 tests fail) |
| `rglob` -> `glob` | caught (subdirectory test) |
| bare-relative module-name registration removed (`from . import storage; storage._x`) | SURVIVED |
| `main` passes `TEST_DIR` instead of `SCRIPTS_DIR` | SURVIVED |

## Findings
1. The `from . import storage` followed by `storage._x` detector (`_imported_module_names`, relative branch) has no test. `test_bare_relative_import_is_reported` only hits the import-name check, which catches it anyway. Add a sample `from . import storage\nstorage._hidden()\n` expecting `storage._hidden`.
2. `main()` wiring of `SCRIPTS_DIR` is untested. `test_real_tree_is_clean` cannot fail when `main` stops scanning scripts. Add a test that `main` passes the scripts directory (for example monkeypatch `SCRIPTS_DIR`, `TEST_DIR`, `SOURCE_DIR` to a tmp tree with a violation in `scripts/` and assert `main() == 1`).
3. Non-blocking gap, note only: `from .pkg import storage` then `storage._x` is not caught (module name not registered). Also `get()._x` call chains. Out of the stated scope.

Verdict: CHANGES REQUESTED
