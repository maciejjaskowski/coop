# Re-review 3 (code + UI) - sticky-thread-header-and-toc-scroll-spy (commit 124f16b, on ad0a931)

Verdict: **APPROVED** (one minor doc note, not blocking).

## Code
- Diff `ad0a931..124f16b`: one new `else if (entry.collapsed && el.hasAttribute("data-default-collapsed")) el.open = false;` branch in `applyCollapse` (`_template/doc.html`), two new UI tests, one blank line removed. No new comment, no new magic constant (test constants are named). Template version stays 57, same as the rest of the task (master is 46).
- Branch regression check by reading: it fires only when the element carries `data-default-collapsed`, which `isUntouchedDefaultSection(s)` renders only for a General/Artifacts section with no comments, replies, items or tabs. Normal sections never reach it (hash-changed branch unchanged). Once a comment, reply, item or tab exists the attribute is no longer rendered, so the section takes the hash branch and opens. A user-opened default section stores `collapsed:false`, so it skips the new branch. The `toggle` listener is wired after the first `el.open` assignment, so the initial set stores nothing.
- Tests: `.venv/bin/python -m pytest -q -p no:tach` gives 276 passed, 1 skipped, 7 failed; the 7 are only `tests/test_token_usage.py` (sandbox).
- Doc note (minor): `agents/ui-inventory.md` lines 328-333 say a default section "starts collapsed when no collapse state is stored" and "any change to it opens it". Now it also stays collapsed on reload while its stored state is collapsed. Suggest one sentence; not blocking.

## UI (real Chrome, Playwright, throwaway in-process hub on port 8203, own temp data dir; script `ui3/ui3.py`, `ui3/A-closed.png`)
Doc: shared note + sections Real, Other.

| Scenario | Result at 124f16b | Same scenario at ad0a931 |
|---|---|---|
| 4 plain reloads (5 loads), no action | General and Artifacts closed on all 5 loads; localStorage `collapsed:true` both | both open from load 2 (round 2) |
| General draft in localStorage, 3 reloads | only General open, Artifacts closed | both opened |
| User clicks General open, 3 reloads | General stays open (`collapsed:false`); Artifacts closed | both opened |
| User opens then closes General, reload | both closed, stored true | both opened |
| Comment sent in General via UI Send button, 3 reloads | General open and stays open, Artifacts closed | both opened |
| User-collapsed Real/Other, reload | they reopen | identical (pre-existing; normal-section branch untouched) |
| Agent changes Other via `PUT /api/section/html`, reload; live change to Real while page open | open | identical |

Notes: a General comment through raw `POST /api/comment` did not render in state (not a UI path), so I used the real Send button. "Agent-changed non-default section opens" cannot be isolated: normal sections reopen on every reload with or without the fix (pre-existing hash behaviour, identical at ad0a931, out of scope, not caused by this commit).

UI test files, one by one (Chrome via Playwright): `test_sticky_thread_header_and_toc_scroll_spy.py` 42 passed (2 new), `test_0017_persist_drafts.py` 15 passed, `test_0036_0041_pinned_note_and_proposal_diff.py` 8 passed.

Defect from review-ui-2 item 1 is fixed. Hub was an in-process thread and exited with the script; plan.md and todo.md untouched.
