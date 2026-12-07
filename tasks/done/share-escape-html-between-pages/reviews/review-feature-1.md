# Feature review 1: share-escape-html-between-pages (commit 919e26c)

Criteria from the task file:
- One shared static script holds `escapeHtml`; all three pages use it. MET. `_template/escape-html.js` is the only definition (rg over repo, excluding .venv and node_modules: one `function escapeHtml`, one `HTML_ESCAPES`). `index.html`, `archive.html`, `_template/doc.html` each load `/_template/escape-html.js`.
- No page defines its own copy. MET (the three own copies are removed; test_shared_escape_html.py asserts it).
- Escaping behaviour unchanged. MET. Same map, same null rule, same regex as the index/archive copies; the doc.html copy gave the same result for all inputs. Checked in Chromium: `escapeHtml('<a href="x">&\'')` gives `&lt;a href=&quot;x&quot;&gt;&amp;&#39;`; null gives ""; 5 gives "5".

Tests run:
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 330 passed, 1 skipped.
- UI `test_0051_titles_in_doc_list_and_archive.py`: 2 passed. `test_0051_sanitized_markdown.py`: 10 passed.

Notes (not blocking):
- The limitation in the task file (old doc copy keeps its own function) has no practical effect in the hub: `GET /<slug>/doc.html` always serves the live template (routes_docs.serve_doc_html); a per-doc doc.html on disk is never read.
- `agents/ui-inventory.md` (line ~180) lists doc page scripts (purify.min.js) but not escape-html.js. Suggest one added mention.
- Template version 67 and changelog entry are present; merge agent renumbers as stated.

Verdict: APPROVED
