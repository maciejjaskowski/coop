# Feature review 1: move-private-use-guard-test-to-its-own-pre-commit-hook

Commit 201e977. Option C (own pre-commit hook). UI review N/A.

## Same detection as the deleted test
I loaded the old `_private_uses` (`git show HEAD~1:tests/test_no_cross_module_private_use.py`) and the new `private_uses`. I ran both on 14 seeded files and compared the output. 0 differences.
- Reported by both: `storage._x`, aliased `s._x`, `import ... as st; st._b`, `interactive_docs._z`, `from interactive_docs.storage import _bar`, `from interactive_docs import _bar`, `from ... import __x` (import with dunder is reported, same as old), multi-violation file.
- Not reported by both (same known gaps, covered by task `harden-private-use-guard-test`): chained `interactive_docs.storage._x`, relative `from .storage import _x`.
- Not reported by both (correct): dunder attribute, own `_x`, `self._p`, clean file.
The scan scope is the same: `src/interactive_docs/*.py` plus `tests/test_*.py`. The real tree gives exit 0.

## Hook and speed
- Hook `no-cross-module-private-use` is `always_run: true`, `pass_filenames: false`. Right.
- `pytest --durations=0`: no mention of the guard. `tests/test_no_cross_module_private_use.py` is gone.
- Full suite 3 times (`-p no:tach`): 327 passed, 1 skipped each time (5.2 s, 2.9 s, 3.3 s). `scripts/check_test_speed.py` exits 0. No flake seen.
- Script tests: 4 passed (0.44 s). `ty check src scripts` passes. `tach check` passes. ADR coverage check exits 0.

## Docs
`agents/TESTING.md` has a new section "Cross-module private-use guard" (hook, direct command, script tests). `agents/dev-practices.md` lists the rule. Both are correct against the code.

## Flags
1. Losing the pytest check: there is no CI, so the only enforcement is pre-commit. A pytest-only run (no pre-commit, for example an agent that runs `pytest` and commits with `--no-verify`) now skips the guard. This is acceptable for the stated option C. TESTING.md says this and gives the direct command. Note: `scripts/test_check_no_cross_module_private_use.py::test_real_tree_is_clean` runs the real scan, but it is outside the default pytest path, so it is not a pytest fallback.
2. Task `tasks/todo/harden-private-use-guard-test.md` still names `tests/test_no_cross_module_private_use.py` (Problem, and the "guard test" wording in the criteria). That file is deleted. The task must be edited to point to `scripts/check_no_cross_module_private_use.py` and `scripts/test_check_no_cross_module_private_use.py`. Not a blocker for this task; do it before that task starts. (Older done-task files also name the old path; they are history, leave them.)

Verdict: APPROVED
