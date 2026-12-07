# Code review round 1: set-default-history-limit-200

Commit f008d27 vs upgrade. Verdict: APPROVED

## Checklist (agents/REVIEW_CODE.md)
- Comments in code: none added. The module docstring line was reworded (ADR 0050 reference); it is a docstring, not a comment. OK.
- Magic constants: config.yaml carries the value (200), env override INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES unchanged (`storage.py` L109, L178, L777 read it from config). No hardcoded limit in src. OK.
- agents/coop-api.md: states default 200, 0 = unlimited, trim on next write. In sync with config.yaml and `rewrite_section_html`. OK.
- agents/architecture.md / ADR 0050: ADR 0050 L19 and L24 state default 200. In sync. OK.
- Tests: use DEFAULT_HISTORY_LIMIT and UNLIMITED names, not bare 200/0. Cover boundary (limit, limit+1), no trim on read, 0 = unlimited, default read from config. Good quality.

## Nits (not blocking)
1. `DEFAULT_HISTORY_LIMIT` and `UNLIMITED` sit mid-file in the test module; move them to the top, under the imports.
2. Offsets `+ 100`, `+ 5`, `+ 6` in tests are small magic numbers. Name them (for example `EXTRA_STORED_ENTRIES`) or derive from one constant.
3. `test_default_history_limit_read_from_config_yaml_is_200` fails if the env var INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES is set in the shell. Accept, or clear it with monkeypatch.delenv and reload the config.
4. Test name says "is_200" while the constant is named; rename to `..._equals_default_history_limit`.
5. ADR 0050 L24 says the history view says when versions were removed. The task file marks this as not done (UI). Make sure a follow-up task exists in tasks/.

## Not verified by me
I did not re-run the suite. The task file reports 304 passed, 1 skipped, and 3 new tests failing with the old config.
