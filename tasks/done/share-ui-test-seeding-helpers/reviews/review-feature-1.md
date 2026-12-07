# Feature review 1: share-ui-test-seeding-helpers (commit 93b2176)

Verdict: CHANGES REQUESTED (one small documentation fix; see review-code-1.md finding 1)

## Acceptance criteria
1. One shared helper seeds a doc with sections: MET (deviation). `seed_doc` is in `tests/ui/seeding.py`, not `tests/ui/conftest.py`. Intent met; deviation documented in the task file. Accepted (see code review).
2. One shared `COMMENT_BOX` used by all UI tests: MET. Only `tests/ui/seeding.py` defines it. 9 files import it. `rg "Comment here" tests` finds one more hit: an inline selector in `test_sticky_thread_header_and_toc_scroll_spy.py:191` inside `page.evaluate` JS. Not a `COMMENT_BOX` definition; non-blocking.
3. UI suite passes one file at a time: MET. Ran all 12 changed files alone: offline_outbox 2, persist_drafts 16, sent_comment_rendering 3 (`-m ""`), survives_reload 3, stale_sent_comment 11, agent_liveness 3, sensitive_mode_memory_only 11, auto_growing 6, contents_panel 6, send_button 7, toolbar_touch_targets 21, wide_screen 19: all passed, no skips. Backend `--ignore=tests/ui`: 361 passed.

## No behaviour change
Compared old inline seeding with `seed_doc` for the four migrated files. Same doc title, same section titles, same html (`<p>{title}</p>`; wide_screen keeps its long paragraph through a constant lambda), same returned slug. Assertions untouched.

## Mutation (git archive copy, /tmp/claude/rvmut)
- `seed_doc` returns a wrong slug: contents_panel and wide_screen fail, send_button and toolbar error. Helper is wired in.
- Section posting removed, or html empty: tests still pass. Same result on the pre-change code (/tmp/claude/rvbase, section post disabled in wide_screen and contents_panel: 19 and 6 passed). So the tests never depended on section content; pre-existing, not caused by this change.

## Other checks
- Unused imports: none (`TestClient`, `app` removed where unused; all new imports used; tests pass).
- No code comments, no new magic constants.
- `adr-test-coverage` hook: `scripts/check_adr_test_coverage.py` globs only `test_*.py`; `seeding.py` is unaffected.
- No forbidden files; `tasks/prioritized.csv` untouched.
- `agents/TESTING.md`: content matches the code, but the insertion is mis-nested (code review finding 1).
- UI review: N/A (tests only).
