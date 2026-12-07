# Feature review 1: verify-sent-comments-rendered-after-reload (commit d9d9bd4)

Verdict: APPROVED

## Checks
- Diff of `_template/doc.html` (v62): `persistOutbox()` now stores all pending entries with status `sent` or `failed`. `restoreOutbox()` restores `sent` as `sent`. `retryAllUnsent()` uses `unsentEntries()` (not `sent`), so a restored `sent` comment is not posted again.
- Backend: `.venv/bin/python -m pytest -q -p no:tach` gave 308 passed, 1 skipped.
- UI, one file at a time with `-m ui`: `test_0017_sent_comment_survives_reload.py` 3 passed; `test_0017_offline_outbox.py` 2 passed; `test_0017_persist_drafts.py` 15 passed.
- Revert check: with `_template/doc.html` taken from 56b2111 (no fix), all 3 new tests FAIL. File restored to d9d9bd4 afterward; worktree clean.
- Live check on a throwaway hub (UI fixture: free port, temp data dir; hubs 8161 and 8123 not touched): send, reload twice shows one `sent` bubble and one line in `comments.jsonl`; comment lands in state.json then shows one confirmed bubble with no `sent` label, also after a reload. Extra ad hoc test (deleted afterward): comment lands while the page is closed, then page opens: exactly one bubble, no `sent` label. Passed.

## Acceptance criteria
- Reproduced on base, recorded in task file: yes.
- Sent comment visible after reload as `sent` until it lands: yes.
- Never lost, never twice: yes (purgeConfirmedPending + commentBlock hide).

## Notes (non-blocking)
- A `sent` entry never landed stays in localStorage without limit; sensitive mode is a separate task (both stated in the task file).
