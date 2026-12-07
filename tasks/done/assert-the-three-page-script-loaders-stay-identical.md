---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P2
---

# Assert the three page script loaders stay identical

## Problem
The loader code (`loadSharedScripts`, `runPageMainScript`, `PAGE_MAIN_SCRIPT_ID`) is copied in `index.html`, `archive.html` and `_template/doc.html`. Nothing stops the copies from drifting.

## Evidence
- Reviews of `replace-document-write-in-page-script-loading`, reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.

## Acceptance criteria
- [ ] Three copies of the loader are textually identical.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Commit 3a4f167 (shares the commit with add-static-test-that-loader-urls-carry-path-prefix: the first commit only printed hook output and did not land).
- Test `test_the_three_page_loaders_are_textually_identical` in `tests/test_replace_document_write_in_page_script_loading.py` compares the loader block (`const PAGE_MAIN_SCRIPT_ID` to the end of the head script) of index, archive and doc.
- Mutants (async=true in index.html only): fails twice. Limit: the test compares text; it does not remove the repetition itself (a shared file cannot load itself).

## Review
- Part of group task `page-loader-hardening`; see `tasks/done/show-error-when-a-shared-script-fails-to-load.md` for rounds and outcome. Final verdict APPROVED (feature, code, UI). Reports in `tasks/done/page-loader-hardening/reviews/`.
