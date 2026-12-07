# Feature review 2: harden-private-use-guard-test (rework 51148d7, prev 5945ef7)

## Prior findings
1. Bare-relative module attribute untested: fixed. New `test_bare_relative_module_attribute_is_reported`.
2. `main()` wiring of `SCRIPTS_DIR` untested: fixed. New `test_main_scans_scripts_directory` (monkeypatches the three dir constants, asserts `main() == 1`).

## Mutation checks (git-archive temp copy of 51148d7)
| Mutation | Result |
|---|---|
| bare-relative module-name registration removed | caught: `test_bare_relative_module_attribute_is_reported` fails (10 pass, 1 fail) |
| `main` scans `TEST_DIR` instead of `SCRIPTS_DIR` | caught: `test_main_scans_scripts_directory` fails (10 pass, 1 fail) |

## Code quality
- New tests and `_make_tree` helper: no comments, no magic constants (sample source is a named module constant; paths come from `tmp_path`). `_make_tree` is small, returns the three dirs, `_scan_sample` reuses it via `guard.scan(*...)`.

## Test run
`.venv/bin/python -m pytest -q -p no:tach scripts/`: 82 passed, 1 failed. The failure is `scripts/bridges/test_daemon.py::test_a_slow_docs_pi_reply_does_not_block_another_docs_reply`. It is flaky and unrelated: it passed in 1 of 3 isolated reruns, and the diff touches only the guard test file. The guard test file passes 11/11.

Verdict: APPROVED
