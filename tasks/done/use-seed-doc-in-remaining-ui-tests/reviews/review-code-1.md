# Code review 1: use-seed-doc-in-remaining-ui-tests (commit 13599e8)

Verdict: APPROVED

Checks against agents/REVIEW_CODE.md:
- No code comments added.
- No magic constants: new `REAL_SECTION_BODIES`, `SECTION_TITLE` are named. `lambda _title: SECTION_BODY_HTML` is a clear idiom.
- Test names unchanged (ADR-numbered names kept).
- Helpers defined before use: `create_thread` moved above the `slug` fixture; the duplicate definition lower in the file is removed.
- Imports: `seeding` public names only (`COMMENT_BOX`, `seed_doc`); no private cross-module imports. Unused imports removed in auto-open file (`TestClient`, `app`).
- Import style matches other ui tests (`from seeding import ...` after third-party block).

## Blocking
None.

## Non-blocking
1. `create_thread` in the sticky-header file wraps `seed_doc` and adds a note; `slug` fixture in the tab-walk file does the same inline. Could share a helper later.
2. `create_thread` takes `section_bodies` as pairs and rebuilds a dict; passing `titles` plus a body function would be simpler.
