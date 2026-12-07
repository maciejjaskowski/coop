---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Share escapeHtml between the doc, list and archive pages

## Problem
Follow-up from the reviews of `escape-titles-in-doc-list-and-archive`. `escapeHtml` is now copied in `_template/doc.html`, `index.html` and `archive.html`. Three copies can drift apart.

## Acceptance criteria
- [ ] One shared static script holds `escapeHtml`; all three pages use it.
- [ ] No page defines its own copy.
- [ ] Escaping behaviour is unchanged (hostile and normal titles).

## Test plan
- Existing UI tests `test_0051_titles_in_doc_list_and_archive.py` and `test_0051_sanitized_markdown.py` still pass.
- Grep: one definition of `escapeHtml` in the repo.

## Implementation
- New `_template/escape-html.js` holds the only `escapeHtml` (plus `HTML_ESCAPES`), served by the existing `/_template` static mount.
- `index.html`, `archive.html` and `_template/doc.html` load it with a script tag; their own copies are removed. The escaping logic is the same as before.
- `_template/doc.html` version bumped to 71 (renumbered at merge from 67), with a changelog entry.
- Tests: new `tests/test_0051_shared_escape_html.py` (script is served, no page defines `escapeHtml`, all pages load it). Full backend suite: 330 passed, 1 skipped. UI: `test_0051_titles_in_doc_list_and_archive.py` (2 passed), `test_0051_sanitized_markdown.py` (10 passed).
- Open questions: none. Limitation: a hub with an old doc copy keeps its own `escapeHtml` until the doc is re-copied from the template. No visual change, so no screenshots.

## Review
Round 1: feature, code and UI reviewers all APPROVED. Reports in `tasks/done/share-escape-html-between-pages/reviews/`; screenshots in `tasks/done/share-escape-html-between-pages/screenshots/`.
- Template version: v71 (renumbered at merge; the branch had v67, upgrade was at v70).
- At merge: `agents/ui-inventory.md` now mentions `escape-html.js` next to `purify.min.js`; the test was renamed to `tests/test_0051_shared_escape_html.py`.
Non-blocking notes:
- If `/_template/escape-html.js` fails to load while the HTML loads, the doc page logs `escapeHtml is not defined` and the list shows no cards. Same dependency as `purify.min.js`; accepted.
- The task file's limitation about old doc copies has no practical effect: the hub always serves the live template.
