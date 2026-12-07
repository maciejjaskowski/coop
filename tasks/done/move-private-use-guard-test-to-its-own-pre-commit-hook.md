---
ui_principle: Code quality
adr: []
findings: []
severity: low
---

# Move the private-use guard test to its own pre-commit hook

## Problem
`tests/test_no_cross_module_private_use.py` parses every source and test file with `ast`. It takes 0.11 to 0.13 s, over the 0.1 s limit of the test speed budget (`agents/TESTING.md`). The pre-commit hook `test-speed-budget` then fails now and then, and a plain retry is needed.

## Decision
The owner chose option C: move the check out of pytest into its own script, run as a pre-commit hook. It stays out of the pytest speed budget.

## Acceptance criteria
- [x] A script (for example `scripts/check_no_cross_module_private_use.py`) runs the same ast scan and exits non-zero with the list of violations.
- [x] `.pre-commit-config.yaml` has a local hook for the script with `always_run: true` and `pass_filenames: false`, in the style of the existing hooks.
- [x] `tests/test_no_cross_module_private_use.py` is removed from pytest, so the pytest suite does not scan with `ast`. Its scan logic lives in one place only.
- [x] A short test, fast and with a tiny sample, proves the script catches a private use and passes a clean sample (it must stay under the speed budget).
- [x] `agents/TESTING.md` says where this guard runs now.
- [x] The hook fails on a deliberate violation and passes on the clean tree.

## Test plan
- Run the script on the tree (clean) and on a temporary sample with a violation.
- Run `pre-commit run --all-files`; run the backend suite and check the speed budget hook passes without retries.

## Notes
- Related: `harden-private-use-guard-test` changes the same scan. Do it before or after in the new script, not twice.

## Implementation
- Added `scripts/check_no_cross_module_private_use.py`: the same ast scan (source plus `tests/test_*.py`), exits 1 and lists violations. Scan logic lives only there; `tests/test_no_cross_module_private_use.py` is removed.
- New always-run local hook `no-cross-module-private-use` in `.pre-commit-config.yaml`.
- Fast tests (clean sample, seeded attribute use, seeded import, real tree) in `scripts/test_check_no_cross_module_private_use.py`, outside the main suite like `scripts/test_collect_metrics.py`. 4 passed in 0.11 s total.
- There is no CI workflow in the repo; `agents/TESTING.md` documents the direct command `python3 scripts/check_no_cross_module_private_use.py`. `agents/dev-practices.md` lists the rule.
- Proof: clean tree exits 0; a seeded `storage._x()` in a temporary test file exits 1 with `test_seed_tmp.py:2 storage._x`. The guard no longer appears in `--durations`; other tests near 0.1 s still vary (not in scope).
- Not done: hardening (chained access, relative imports, `scripts/`) stays in `harden-private-use-guard-test`, which now targets the new script.

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED. Reports in `tasks/done/move-private-use-guard-test-to-its-own-pre-commit-hook/reviews/`. No screenshots (tooling only).
Non-blocking notes:
- There is no CI, so a pytest-only run skips the guard; the hook is the only enforcement. Documented in `agents/TESTING.md` with the direct command.
- The glob and directory literals (`"*.py"`, `"test_*.py"`, `"src"`, `"tests"`) are inline in the script, like the sibling scripts.
- `sys.path.insert` in the script test is accepted (`scripts/` is not a package).
- `tasks/todo/harden-private-use-guard-test.md` named the deleted test file; edited at merge to point to the new script and its test.
