# Feature review 2 (regression only): i18n-locale-aware-formatting, ff159df

Verdict: APPROVED

The rework changes only the scan test and two cache keys (`datumKey`, `actionsKey` now `catalogLanguage()`). Feature behaviour (Intl times and numbers with the catalog language, "1,5 s" in Polish) is unchanged. `tests/ui/test_0054_locale_aware_formatting.py` 7 passed; backend 503 passed. No regression.
