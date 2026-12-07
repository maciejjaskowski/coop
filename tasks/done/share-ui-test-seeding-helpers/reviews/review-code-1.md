# Code review 1: share-ui-test-seeding-helpers (commit 93b2176)

Verdict: CHANGES REQUESTED (one doc finding; everything else non-blocking)

## Findings
1. MEDIUM (docs, trivial fix): `agents/TESTING.md` lines ~107-111. The new `seeding.py` bullet was inserted between the `tests/ui/conftest.py` bullet and its sub-bullets. `hub`, `browser`, `viewport`, `page` now render as children of the `seeding.py` bullet, next to `seed_doc`. Fix: move the `seeding.py` bullet (with its two sub-bullets) after the `page` sub-bullet.
2. LOW: `tests/ui/test_tab_walk_controls_not_covered_by_sticky_bars.py:43-47` and `test_sticky_thread_header_and_toc_scroll_spy.py` (several fixtures) still repeat the create-doc and post-sections loop. `seed_doc(title, titles, lambda _t: SECTION_BODY_HTML)` fits the tab_walk file. Follow-up, not blocking. The 0017/0052 files seed through `page.request`, a different mechanism; out of scope.
3. LOW: inline comment-box selector in `test_sticky_thread_header_and_toc_scroll_spy.py:191` (JS string). Could use `COMMENT_BOX`.

## Deviation: seeding.py instead of conftest.py
Claim: `tests/conftest.py` and `tests/ui/conftest.py` share the module name `conftest`, so importing constants from it is fragile. Checked in a git archive copy (no `__init__.py` in tests/ or tests/ui/, prepend import mode). The names do collide. In my probes, `from conftest import X` resolved to `tests/ui/conftest.py` when the ui file ran alone, with a backend file first, and with a backend file last. So it did not break in those orders; the fragility is real in principle (the import depends on sys.modules shadowing and collection order) but I could not make it fail. Pytest guidance also discourages importing from conftest. The helpers are plain functions and constants, not fixtures, so a plain module is the cleaner design. `from seeding import ...` works because pytest prepends `tests/ui` to sys.path; confirmed by all 12 file runs. Verdict: acceptable, documented in the task file and TESTING.md. Non-blocking.

## Checklist
- Comments in code: none. No new magic constants (`COMMENT_BOX`, `VISIBLE_COMMENT_BOX`, `LONG_PARAGRAPH_HTML` named).
- Leftover `COMMENT_BOX` definitions in tests/ui: none (only seeding.py).
- Unused imports: none in the 12 changed files.
- `adr-test-coverage`: scans `test_*.py` only; unaffected.
- agents/coop-api.md and architecture.md flags: no src change; not affected.
- Test file names vs ADR: no new test files.
- Forbidden files / prioritized.csv: untouched.
