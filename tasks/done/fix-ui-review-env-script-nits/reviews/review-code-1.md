# Code review 1: fix-ui-review-env-script-nits (commit 877265a)

Verdict: APPROVED

Rules from agents/REVIEW_CODE.md:
1. Comments: none added in `scripts/ui_review_env.sh` or `scripts/test_ui_review_env.py`. Pass.
2. Magic constants: `VENV_BIN_DIR_NAME` and `REGEX_SPECIAL_CHARACTERS` are named. Script-local defaults are env-overridable as before; config.yaml does not apply to a shell dev tool. Pass.
3. Docs in sync: rg over agents/, plan.md, CLAUDE.md finds no text describing the install hint, RUN_PATTERN or UI_REVIEW_PW_PYTHON beyond the unchanged usage text. agents/coop-api.md and architecture.md flags are not affected (no API or flag change). Pass.
4. Test names: describe behaviour (`test_install_hint_...`, `test_run_pattern_matches_the_python_path_literally`). Task has `adr: []`, so no ADR number mapping applies. Pass.
5. Tests: mutation-checked (reverting escaping, and replacing the bin-dir check with `if true`, each fail exactly one new test). `pytest -q scripts` 135 passed.
6. Non-blocking: `PW_BIN_DIR` is computed and then `basename` is taken again in the `if`; `PW_VENV_DIR` is computed even when unused. Fine as is.
7. Non-blocking: the sed expression relies on the bracket-expression `[][\.*^$+?(){}|/]` being parsed identically by BSD and GNU sed; verified on macOS only.
