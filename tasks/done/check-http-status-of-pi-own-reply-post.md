---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: medium
---

# Check the HTTP status of pi's own reply post

## Problem
When pi posts its answer itself (`curl` to `POST /api/reply` in a `bash` tool call), the bridge treats the post as done if the tool call ended without `isError`. A `curl` that exits 0 with an HTTP error (for example 400 or 500) still counts as posted. The daemon then sends only the empty `answered` reply, so the comment is marked answered while the answer is lost. Found in the review of `investigate-duplicated-pi-reply-blocks`.

## Acceptance criteria
- [ ] A reply call whose HTTP status is not 2xx is not counted as posted, so the bridge posts the final text itself (old path).
- [ ] Either `scripts/bridges/pi_skill_prompt.md` tells pi to use `curl -f` (non-zero exit on HTTP error), or the bridge reads the status from the tool output; the chosen way is documented in ADR 0044.

## Test plan
- `scripts/bridges/test_pi_rpc.py`: a reply call with an HTTP error result is not reported as posted by pi.
- `scripts/bridges/test_daemon.py`: that turn still gives one answer from the bridge.

## Implementation
- `scripts/bridges/pi_rpc.py`: a reply call counts as posted only when its `bash` command mentions `/api/reply`, carries curl's `-f`/`--fail`/`--fail-with-body` flag, and ends without `isError`. Chosen way: the flag, not reading the status from tool output (Pi's tool result format is not part of the protocol the bridge relies on).
- `scripts/bridges/pi_skill_prompt.md`: tells Pi to always use `curl -f`.
- `adr/0044-pi-rpc-bridge-redispatch.md`: amendment 2026-12-06 (Proposed).
- Tests: `test_pi_rpc.py` (no flag is not posted; `--fail-with-body` and `-fsS` are posted), `test_daemon.py` (uncounted own post gives one answer from the bridge).


## Review
Round 1 (commit 66cf42f): feature APPROVED, code APPROVED, UI N/A (no UI). Reports in `tasks/done/check-http-status-of-pi-own-reply-post/reviews/`.
Evidence: full suite 349 passed, 1 skipped; `scripts/bridges` 67 passed; mutation (flag check removed) fails `test_reply_posted_by_pi_itself_is_reported[reply-call-without-fail-flag]`. ADR 0044 amendment (2026-12-06) stays `Proposed`; merge kept both amendments (section-creation failure and curl -f).
Known limits (follow-up `harden-curl-fail-flag-check-in-pi-own-reply`): `curl -f ... || true` and pipes hide failures; `| grep -f` and `-d 'a -f b'` count as posted falsely; the new `test_daemon.py` guard test passes without the fix (uses the default FakeBridge). Not confirmed against a live Pi that a non-zero curl exit becomes `isError`.
