---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P2
---

# Add a static test that loader URLs carry PATH_PREFIX

## Problem
A mutant that drops `PATH_PREFIX` from the loader survived all static tests. Only the UI test caught it.

## Evidence
- Reviews of `replace-document-write-in-page-script-loading`, reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.

## Acceptance criteria
- [ ] A static test fails when a page loader builds a script URL without `PATH_PREFIX`.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Commit 3a4f167. Test `test_every_loader_script_url_carries_path_prefix`: the only `.src =` assignment in each loader block is `PATH_PREFIX + route`.
- Mutant (doc.html `script.src = route`): fails twice.

## Review
- Part of group task `page-loader-hardening`; see `tasks/done/show-error-when-a-shared-script-fails-to-load.md` for rounds and outcome. Final verdict APPROVED (feature, code, UI). Reports in `tasks/done/page-loader-hardening/reviews/`.
