# Code review 1 - pass-comment-id-to-pi-so-its-own-reply-carries-it

Verdict: CHANGES REQUESTED

1. BLOCKING: `scripts/bridges/test_pi_rpc.py:496` thread call misses the new `comment_id` argument; test fails (see feature review finding 1). Run `scripts/bridges` tests too, they are outside `testpaths`.
2. Comments: the diff adds no `#` comments and no new test comments. Docstring edits (module docstrings in `daemon.py`, `pi_rpc.py`, `Bridge.send` docstring) follow how these files already document behaviour (large module docstrings, existing method docstring). Acceptable. Not changed: `daemon.py` still has the pre-existing `#` comment block above the normal-reply thinking post (pre-existing, non-blocking, it says "before" which stays true for that path).
3. Formatting nit: `pi_rpc.py` module docstring line "...`POST /api/reply` so its own reply is linked to the comment) each on its own line, followed by ..." is one very long line; `_send_locked` signature and several test lines exceed the width used elsewhere. Non-blocking; wrap them.
4. Magic constants: none new. The prompt template is a module constant.
5. Docs sync: `agents/coop-api.md` already documents `comment_id` semantics for `POST /api/reply`; no hub change, so no update needed. `agents/architecture.md` has no flag for this; no change needed. Optional: mention that pi must send `comment_id`.
6. Test names vs ADR numbers: new tests live in `scripts/bridges/test_daemon.py`/`test_pi_rpc.py`, which have no ADR number in the name; pre-existing naming, non-blocking. Bridge tests are not in `testpaths` (pre-existing).
7. Imports: no new cross-module imports, none private.
8. Forbidden files: none in the diff (only bridge files, tests, task file moves). `git status` of the worktree is clean.
9. Test gap: no test asserts `pi_skill_prompt.md` mentions `comment_id` (acceptance criterion 1). Suggest a small test reading the file.
10. Security: see feature review; low risk, non-blocking.
