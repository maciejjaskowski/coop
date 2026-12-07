# UI review 2 (regression only): i18n-locale-aware-formatting, ff159df

Verdict: APPROVED

UI runs one file at a time, unsandboxed, in the worktree:
- `test_0054_locale_aware_formatting.py`: 7 passed
- `test_0054_language_switcher.py`: 14 passed
- `test_0054_dynamic_strings.py`: 22 passed

The cache keys (`datumKey`, `actionsKey`) now use `catalogLanguage()`. Switcher redraw and dynamic strings are unaffected. No regression.
Note: two stale UI pytest processes (pids 6137 and 81342, from other worktrees, idle over 5 hours) held slots. I did not stop them. Live UI runs stayed at 2 or fewer.
