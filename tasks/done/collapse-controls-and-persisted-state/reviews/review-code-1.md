# Code review 1: collapse-controls-and-persisted-state (commit 38c2073)

Verdict: CHANGES REQUESTED (small)

Run: `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui` -> 266 passed, 1 failed (tests/test_token_usage.py, sandbox-only). UI tests unverified (Playwright not installed). No Python changed, so ty, tach and the speed budget are not affected (not run).

## Checklist (agents/REVIEW_CODE.md, dev-practices.md)
- Comments: none added in JS or Python. The version-58 explanation sits in the header HTML comment, the repo's version-note convention; version 57 -> 58 bumped, entry follows the v57 format.
- Magic constants: JS uses `AUTO_OPEN_ON_REPLY_KEY`, `REPLY_FOLD_KEY`, `OUTDATED_IMPLEMENTATION_STATUS`, `OUTDATED_TAGS` - good. Bare values remain:
  - tests/ui/test_collapse_controls_and_persisted_state.py `toggle_summary`: `position={"x": 200, "y": 10}`.
  - same file, hide-outdated test: `page.wait_for_timeout(100)` (bare number and a fixed sleep; use a condition wait).
  - same file, keyboard test: `bars_bottom - 1` tolerance.
  - `_template/doc.html` `.collapse-updated-dot`: hard-coded `#e11d48` (use Tailwind `bg-rose-600`).
- Env/config rule: not applicable (browser code).
- CONTEXT.md: no new terms. Missing: "updated dot", "outdated section", "fold (reply)", "auto-open on new reply". The code and task mix "unread dot" and "updated dot"; CONTEXT.md already has "unread" (line ~80) for another concept. Pick "updated" and define it.
- Docs sync: prd 4.2.11 and ui-inventory 4.1/12.1 updated. ui-inventory 4.3 has a broken sentence (feature review item 5). `agents/coop-api.md` and `agents/architecture.md` flags: no API, state.json or flag change, so no update needed.
- Test conventions: tests/ui, `pytestmark = pytest.mark.ui`, `_adr_none` suffix, `hub`/`page` fixtures - OK. Missing tests: corrupted localStorage, old entry without `seen`, Collapse all keeping the dot, tag `done`, General/Artifacts and unread exclusions.
- Structure: `applyCollapse` mixes state read, DOM write and dot toggle. The `__appliedOpen` expando guard is fragile (any new code that sets `el.open` relies on the toggle handler); consider a named helper. Acceptable.
- Defects (see feature review): Collapse all overwrites `seen`; `foldedReplyIds()` and `loadCollapseState()` do not validate shape.
- Commit hygiene: task file moved tasks/todo -> tasks/review in the same commit; screenshots under tasks/review/<task>/screenshots; no unrelated files.

## Numbered change requests
1. tests file `toggle_summary`: name the click-position constant.
2. tests file hide-outdated: replace `wait_for_timeout(100)` with a condition wait.
3. tests file keyboard test: name the `- 1` tolerance.
4. `_template/doc.html` `.collapse-updated-dot`: remove hard-coded `#e11d48`.
5. `CONTEXT.md`: add the terms above; unify "updated" vs "unread".
6. `_template/doc.html` `foldedReplyIds()` and `loadCollapseState()`: validate shape.
7. `_template/doc.html` `setSectionsCollapsed()`: do not advance `seen` when collapsing.
8. `agents/ui-inventory.md` 4.3: fix the broken sentence.
9. Add the missing tests listed above.
