# Code review 1: show-sensitive-note-in-sticky-thread-bar (commit 9db7295)

Checked against agents/REVIEW_CODE.md:
- Comments: none added in JS or tests. The only new comment text is the v89 entry in the template version history (allowed).
- Magic constants: none new. `SENSITIVE_NOTE` const removed; text now in catalog. Test constants are named.
- Catalog key `sensitive.note` present in `en` and `pl`; read through `t()`; re-rendered in `setUiLanguage` and at load.
- `textContent` used for the note (no innerHTML).
- Docs: `agents/ui-inventory.md` updated and matches. `agents/coop-api.md` and architecture flags: no API or flag change, in sync.
- Test file name `test_0052_sensitive_note_in_thread_bar.py` matches ADR 0052.
- Template version 89 bumped (header and history).

Findings:
1. Non-blocking: `page.wait_for_timeout(100)` in `open_long_thread` is an unnamed constant. Name it or wait on a condition.
2. Non-blocking: the tests do not cover a long purpose line or long title; add one case.
3. Non-blocking: `test_sticky_thread_header_and_toc_scroll_spy` failed once in a full run under heavy parallel load (1 failed, 41 passed) and passed on both reruns (42 passed). Looks like a timing flake, not caused by this change.

APPROVED
