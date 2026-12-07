---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Harden the placeholder substitution of the doc page

## Problem
Follow-up from the review of `escape-doc-title-in-page-head` (merged into `upgrade`).

In `routes_docs.py` (`doc_html = template_html.replace("{{DOC_SLUG}}", ...)...`) the placeholders are replaced one after another.

## Scope
- (a) The doc title is substituted before the other placeholders, so a title that contains `{{SENSITIVE_MODE}}` (or another placeholder) is substituted again. Substitute the title last, or substitute all placeholders in one pass.
- (b) `{{DOC_SLUG}}` is substituted raw, and it is a JS const and a `localStorage` key part. Verify that the slug charset is restricted (the slug generator keeps `[a-z0-9-]`; check that a slug from `POST /api/docs` or from a directory name cannot hold other characters). If it can, escape it for the JS context or reject it.
- Dropped: the over-long line near line 136 of `agents/ui-inventory.md` does not exist on `upgrade` (no line is over 75 characters there).

## Acceptance criteria
- [ ] A title containing `{{SENSITIVE_MODE}}`, `{{DOC_SLUG}}` or `{{OUTBOX_CONFIG}}` shows as literal text in the page.
- [ ] A slug with a character outside the allowed set is rejected or escaped; a test proves it.

## Test plan
- Backend suite: render a doc page with such a title and such a slug; assert the served HTML.

## Implementation
- `routes_docs.py`: `serve_doc_html` substitutes all five placeholders in one `re.sub` pass (`DOC_PLACEHOLDER_PATTERN`). A title with a placeholder stays literal.
- `storage.py`: `DOC_SLUG_PATTERN` (`[a-z0-9-]+`). `serve_doc_html` returns 404 for a slug that does not match. `slugify` already gives only this set; a hand-made directory name could not be checked before.
- Docs: `agents/coop-api.md`, ADR 0051 (status line unchanged).
- Template: not changed, no version bump.
- Tests: `tests/test_harden_doc_page_placeholder_substitution.py` (4 tests; all 4 fail without the change). Full suite: 312 passed, 1 skipped.
- Open questions: none. Limitation: a non-matching slug gives 404, not an escaped page.

### Rework 1
- Slug guard is now the first line of `serve_doc_html`, before any disk access.
- The placeholder pattern is built from the keys of `placeholder_values`; names exist once.
- `SLUG_CHARACTERS` in `storage.py` is the one charset for `slugify` and `DOC_SLUG_PATTERN`; both sit with the top constants.
- Tests: the title test no longer repeats the title check; the generated-slug test is replaced by a legacy slug test (`Legacy_Doc`) that fails without the guard.
- Follow-up tasks: `style-404-page-for-unknown-doc-slug`, `hide-legacy-docs-with-invalid-slug-from-doc-list`.
