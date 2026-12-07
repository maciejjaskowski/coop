# Code review, round 2: tell-user-when-slug-was-shortened (rework c7c1475)

Checked against `agents/REVIEW_CODE.md`.

- Comments: none added in `index.html` or the tests. PASS.
- Magic constants: new test uses named `PHONE_VIEWPORT`; other values reuse the existing named constants. PASS.
- Naming: unchanged and clear. `noticeEl` is declared at `index.html:219` before use in the submit handler. PASS.
- Round 1 finding 1 (ui-inventory 1.5): section now lists `showSlugNotice(data)`, `#new-doc-notice` with `role="status"`, amber, "wraps long slugs" (matches `break-all`), shown only when `slug_shortened: true`, and "The submit handler hides it before each create" (matches `index.html:347`). The wording is accurate. FIXED.
- Round 1 finding 2 (`role="status"`): present in `index.html:26`; mutation (remove role) fails `test_notice_is_a_polite_status_region`. FIXED.
- Tests: no duplicate setup beyond the shared `create_from_form` helper. Backend `353 passed, 1 skipped`; UI `5 passed`.
- Note (not a code defect, see feature review): removing the submit-time hide alone is not caught by any test.

Verdict: APPROVED
