# Feature review 1: harden-doc-page-placeholder-substitution (HEAD 388648e)

Verdict: APPROVED

## Acceptance criteria
- [x] Title with `{{SENSITIVE_MODE}}`, `{{DOC_SLUG}}`, `{{OUTBOX_CONFIG}}`, `{{DRAFTS_CONFIG}}`/`{{DOC_TITLE}}` renders literally in `<title>`, `#thread-bar-title` and `<h1>` (live check on throwaway hub, port 8291, temp data dir). JS consts (`DOC_SLUG`, `SENSITIVE_MODE`, `OUTBOX_CONFIG`, `DRAFTS_CONFIG`) stay correct; no double substitution (single `re.sub` pass).
- [x] Slug outside `[a-z0-9-]+` is rejected: hand-made dirs `bad"q` and `Up_per` give 404; `ok-1` and generated slugs (`abc-def-9`, digits, hyphens, `-2` collision suffixes) give 200.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach`: 312 passed, 1 skipped.
- With `routes_docs.py` and `storage.py` from HEAD~1 (temp copy, worktree untouched): all 4 new tests fail.

## DOC_SLUG_PATTERN vs legitimate slugs
All code paths that create slugs (`create_doc`, group slug, notes/sections in routes_comments) use `slugify`, which emits only `[a-z0-9]` and `-`. Collision suffix is `-N`. RESERVED_SLUGS are not matching names anyway. No path produces uppercase/underscore. Only risk: a dir created by hand or by an older version with such characters now 404s on `doc.html` (but is still reachable via other API routes). Accepted limitation, documented in the task.

## Findings (all low, non-blocking)
1. Low: in `serve_doc_html` the `DOC_SLUG_PATTERN` check runs after `load_doc_state(slug)` and `template_html` read. Moving it first would skip needless I/O. Cosmetic.
2. Low: other routes (`/api/state?doc=`) still accept non-matching hand-made slugs; only the HTML page is gated. Out of scope per the task.
3. Info: hub 8161 (PID 35788) untouched; throwaway hub stopped by PID.
