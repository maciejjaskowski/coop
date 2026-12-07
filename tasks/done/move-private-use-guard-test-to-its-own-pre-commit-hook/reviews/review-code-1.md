# Code review 1: move-private-use-guard-test-to-its-own-pre-commit-hook

Checked against agents/REVIEW_CODE.md. UI review N/A.

- Comments: none in the code (module docstrings only, same style as `scripts/check_test_speed.py`). Names (`private_uses`, `scan`, `_is_private`) are clear.
- Magic constants: the prefixes and package name are named constants (`PACKAGE_NAME`, `PRIVATE_PREFIX`, `DUNDER_PREFIX`, paths from `REPO_ROOT`). Minor: the globs `"*.py"`, `"test_*.py"` and the dir names `"src"`, `"tests"` are inline literals. Same style as the sibling scripts, which do not use config.yaml. Not a blocker.
- Docs in sync: TESTING.md and dev-practices.md match the hook id, script path and commands. `agents/coop-api.md` and the architecture implementation flags are not affected (tooling only).
- Private cross-file imports: none. The test imports public `scan`, `main` and the script exposes public `private_uses`. The old private `_private_uses` is no longer used across files.
- Logic is a faithful move (see review-feature-1: 0 diffs on 14 seeded cases). The scan logic exists in one place only.
- `ty check src scripts`: all checks passed (strict, includes the new test file). `tach check`: all modules validated. Suite 327 passed x3.
- Follow-up (outside this task): `tasks/todo/harden-private-use-guard-test.md` names the deleted test file.
- Nit: `sys.path.insert` in the script test is a small hack. It is needed because `scripts/` is not a package. Accepted.

Verdict: APPROVED
