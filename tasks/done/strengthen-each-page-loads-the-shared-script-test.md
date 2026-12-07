---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P2
---

# Strengthen test_each_page_loads_the_shared_script

## Problem
`test_each_page_loads_the_shared_script` in `tests/test_0051_shared_escape_html.py` now checks only that the URL appears in the page.

## Evidence
- Reviews of `replace-document-write-in-page-script-loading`, reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.

## Acceptance criteria
- [ ] The test fails when a page names the shared script but does not load it through the loader.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Commit 7c29151. `test_each_page_loads_the_shared_script` (`tests/test_0051_shared_escape_html.py`) now finds the shared URL inside the `loadSharedScripts([...]).then(runPageMainScript)` call, not anywhere in the page.
- Mutants: route renamed in the archive call, and the URL kept only in an HTML comment: both fail twice.

## Review
- Part of group task `page-loader-hardening`; see `tasks/done/show-error-when-a-shared-script-fails-to-load.md` for rounds and outcome. Final verdict APPROVED (feature, code, UI). Reports in `tasks/done/page-loader-hardening/reviews/`.
