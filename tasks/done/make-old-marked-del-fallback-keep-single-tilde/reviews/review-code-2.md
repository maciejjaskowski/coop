# Code review 2: make-old-marked-del-fallback-keep-single-tilde (commit 8445929)

Verdict: APPROVED

Round 1 finding 1 is fixed:
- Stale comment removed from `_template/doc.html` (the code/infostring sentence is gone; no other stale mention).
- `mdRenderer.code` takes only the token (`token.lang`, `token.text`); dead fallback removed.
- `agents/ui-inventory.md` now says `mdRenderer.del` and `mdRenderer.code` take only the token object; consistent with code and the marked 15.0.12 pin. v112 history entry still accurate.

Checks: backend pytest 543 passed; `tach check` OK; UI test_0051_strikethrough_disabled.py 12 passed; test_0051_sanitized_markdown.py 10 passed (real Playwright).
Mutation (git archive copy, 2 runs): `${token.text}` -> `${token.xyz}` in the fenced-code branch fails `test_tildes_inside_code_stay_code` both times. Fenced rendering is covered.
No findings.
