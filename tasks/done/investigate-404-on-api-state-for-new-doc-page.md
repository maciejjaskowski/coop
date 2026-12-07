---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P2
---

# Investigate the 404 on GET /api/state for a new doc page

## Problem
A freshly created doc page logs a 404 for `GET /api/state?doc=<slug>` and a console error about 300 ms after load, with and without a prefix. The error existed before this change.

## Evidence
- Reviews of `replace-document-write-in-page-script-loading`, reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.

## Acceptance criteria
- [ ] The cause is known. A new doc page logs no 404 and no console error, or a test records why the 404 is expected.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Cause (found, in our code): `get_state` and `serve_doc_asset` in `src/interactive_docs/routes_docs.py` checked `path.is_relative_to(storage.DATA_DIR)`, but `storage.doc_dir` resolves symlinks. When `DATA_DIR` is not a resolved path (a symlink, or macOS `/var` vs `/private/var`), every doc fails the check: `GET /api/state` answers 404 on each poll (every 2.5 s, so about 300 ms after load for the first one) and the asset route 404s too. Production resolves `DATA_DIR` at start (`_load_config`), so it hits only setups that set `storage.DATA_DIR` by hand (tests, probes). I reproduced it with an unresolved temp dir and saw it vanish with a resolved one.
- Fix (commit e9074bc): compare and `relative_to` against `storage.DATA_DIR.resolve()` in the three places.
- Tests: `tests/test_investigate_404_on_api_state_for_new_doc_page.py` (3: state of a new doc and an asset served with a symlinked `DATA_DIR`; unknown doc still 404), `tests/ui/test_investigate_404_on_api_state_for_new_doc_page.py` (new doc page behind a symlinked `DATA_DIR`, 3 s of polling: no failed response, no console error). Against the code before the fix: 2 backend tests fail and the UI test fails, each twice.
- Limit: I could not prove that this is the exact setup of the original review report; it is the only 404 cause found in the code.

## Rework round 1
- `storage.resolved_data_dir()` is the one place that resolves `DATA_DIR` (per request, tests monkeypatch it); `routes_docs.py` uses it in the three checks (review C5).
- The UI test now makes its symlink inside its own `tmp_path` (C6).
- Two new backend tests guard containment: a doc dir that is a symlink to outside `DATA_DIR` answers 404 on `/api/state`, and an asset symlink to an outside file answers 404. Replacing the state containment check with `True` fails the first.

## Review
- Part of group task `page-loader-hardening`; see `tasks/done/show-error-when-a-shared-script-fails-to-load.md` for rounds and outcome. Final verdict APPROVED (feature, code, UI). Reports in `tasks/done/page-loader-hardening/reviews/`.
