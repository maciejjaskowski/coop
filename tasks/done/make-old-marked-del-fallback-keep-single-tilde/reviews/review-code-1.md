# Code review 1: make-old-marked-del-fallback-keep-single-tilde

Verdict: CHANGES REQUESTED (finding 1 only; small)

Checks: backend `pytest -p no:tach --ignore=tests/ui` 543 passed; `tach check` OK; UI file test_0051_strikethrough_disabled.py 12 passed. Mutations on a `git archive` copy: unpin URL fails the pin test (2 runs); always-double delimiter fails the tilde test (2 runs).

1. Stale comment in `_template/doc.html` (~line 1112): "The code/infostring vs. single-token renderer signature differs across marked versions (changed for CDN "latest"), so both are handled below." After the pin this is misleading, and the `code` old-signature branch is now dead code for the same reason as the removed `del` branch. REVIEW_CODE.md: a comment means a naming problem. Update or remove the comment (or drop the dead `code` fallback). `agents/ui-inventory.md` line ~240 says the token shape "cannot drift", which conflicts with the retained `code` fallback.
2. Non-blocking: v112 may collide with another branch; merge agent renumbers.
3. OK: template version 112 in header and history entry present; `agents/ui-inventory.md` CDN list updated; `agents/coop-api.md` and `agents/architecture.md` flags not affected; no config constants needed; test file `tests/ui/test_0051_strikethrough_disabled.py` matches ADR 0051; test names state behavior.
