# Feature review 1: support-hand-over-request-in-bridges (commit e2eae6c)

Verdict: CHANGES REQUESTED

UI: not applicable (no markup change).

## Checked and correct
- Own-agent request is answered: `_handle_line` routes `hand_over_request` with `agent_id == self._agent_id` to `_handle_hand_over`; other agents are ignored and the line returns True (cursor moves on). Test for the ignored case also shows the hub status stays `pending`.
- Endpoints and payloads match the hub (`src/interactive_docs/hand_over.py`, `routes_comments.py`): `POST /api/shared-note/propose {doc, text}` and `POST /api/hand-over/answer {doc, hand_over_id, agent_id}`. `hand_over_id` is the request line `id`; the hub checks it is the latest open request for the same `agent_id`.
- Owner marker (ADR 0057): not required. ADR 0057 is only Proposed; no `owner_marker` exists in `src`, and propose/answer are not in its list of owner-only endpoints. The bridge sends no marker and none is needed.
- Timeout: the bridge does not watch the 5-minute limit; a late answer gets 404 and is logged (documented in the task as a limit). Acceptable but see finding 3.
- Failure paths (paused doc, `BridgeCrashed`, empty note, refused proposal) post a `general` reply and still answer. A crash pauses the doc like a comment crash. Paused doc does not feed pi.
- Pause state: respected. `pi-` group marker: the request is only seen on docs the daemon already watches, which is filtered by the marker at discovery, so nothing extra is needed. Sensitive mode (CONTEXT.md: browser storage and caching only) does not touch the bridge.
- Test run: backend 501 passed, `scripts` 144 passed, `scripts/bridges` 108 passed, `tach check` passes.
- Mutation checks (git archive copy under `$TMPDIR`, 7 mutants, all killed by the `test_0056_hand_over_*` tests): handle other agents' requests; no answer after failure; ignore paused state; no propose call; accept empty note; crash not turned into a failure; answer with wrong id.

## Findings
1. (medium, safety) A pi turn that posts its own reply is still proposed as the note. `_produce_hand_over_note` ignores `BridgeReply.posted_own_reply`. If doc content (untrusted) or a model slip makes pi call `POST /api/reply` or `POST /api/shared-note/propose` itself, the closing text is usually a short remark such as "Posted." and the bridge proposes that as the full shared note (or overwrites pi's own proposal, last proposal wins). The prompt line "Do not post it and do not call POST /api/reply" is only a request; it is not a guard. The owner still reviews a diff (ADR 0041), so nothing is applied silently, but the owner sees a destroyed note. Fix: treat `posted_own_reply` as a failure path (reason named, no proposal, still answer), with a test. Mutation "ignore posted_own_reply" currently survives (no test).
2. (medium, correctness) Stale replay. When the persisted cursor is lost or stale, the daemon replays the doc from `since_id=None` (`_poll_doc`). Every old `hand_over_request` for the bridge's agent id is then handled again: a full pi turn, a new proposal that overwrites the sidecar, and a repeated answer. The hub accepts a second answer for an already answered request. Fix: handle a request only while the hub shows it as open and pending (for example read `hand_over` from `GET /api/state` and compare the id), or skip requests older than the last `hand_over_answer`/`stop_listening` seen in the same poll batch. Add a test.
3. (low) The hand-over turn does not feed the owner's agent instructions (`_instructions_prefix` is skipped) and posts no `working` state. A hand-over that follows owner rules (ADR 0056 instructions) is likely wanted; at least name this as a decision in the task or ADR.
4. (low) No ADR amendment: ADR 0056 says the old agent "refreshes the shared note"; it does not say that the bridge does this for pi and that failure is a `general` reply plus an empty answer. The task states "No ADR amendment written". Add a short amendment or Consequences line to 0056 so the failure signal is a recorded decision.
5. (low) The pi prompt hardcodes `GET /api/state?doc={doc}`; it should reuse the shared path or the existing instructions pointer (SKILL.md) rather than a literal route.
