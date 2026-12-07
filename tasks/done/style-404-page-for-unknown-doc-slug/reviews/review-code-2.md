# Code review, round 2: style-404-page-for-unknown-doc-slug (commit e2efe59)

1. Magic constant (blocking in round 1): FIXED. `NOT_FOUND_STATUS_CODE = 404` in `routes_docs.py`, used in `doc_not_found_page`. Both test files import it; no literal 404 left in the new tests.
2. Vacuous test (blocking in round 1): FIXED. `HOSTILE_SLUG = "%3Cscript%3Ex"`; the mutation "append slug to page" now fails the test.
3. `agents/ui-inventory.md` section 2b added. It matches the template: static, 404, "404" label, heading, sentence, link to `/`, link >= 44 px, focus ring, no script. Accurate.
4. New UI test `tests/ui/test_style_404_page_for_unknown_doc_slug.py`: named constants, `pytestmark = pytest.mark.ui`, no comment. Fine.
5. Follow-up task file and CSV row are sane.
6. Test naming (ADR reference): left as before, non-blocking.
7. Suite: 355 passed, 1 skipped. UI test: 1 passed with the Playwright python.

Verdict: APPROVED
