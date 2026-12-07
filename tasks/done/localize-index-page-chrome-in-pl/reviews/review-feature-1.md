# Feature review 1: localize-index-page-chrome-in-pl (commit eccdbe6)
Verdict: APPROVED

1. Claim verified. index.html binds the three task strings to the catalog: badge `data-i18n-text="index.sensitive_badge"` (line 20), New thread button `index.new_thread_submit` (line 31), Archive button `t("index.archive")` (line 105). en.json and pl.json hold all three keys with different values (Sensitive information / Informacje wrazliwe; New thread / Nowy watek; Archive / Archiwizuj). The task names exactly these three strings; all are covered.
2. Acceptance: catalog-driven en+pl (yes); language change alters them (tested via stored language + reload; no in-page switcher on index, noted by implementer); archive.html untouched, covered by test_0054_server_rendered_pages.py.
3. Screenshots index-pl-1440.png shows Polish strings (badge, "Nowy watek", "Archiwizuj"). UI review N/A (no product change).
4. Tests: new file 3 passed; backend 501 passed, scripts 149 passed, tach OK.
