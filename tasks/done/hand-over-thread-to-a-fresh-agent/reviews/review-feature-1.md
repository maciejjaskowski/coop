# Feature review 1: hand-over-thread-to-a-fresh-agent (commit cfbd794)

Verdict: APPROVED

Checked against the task file and ADR 0056 (accepted; answers Q1-Q4).

Test evidence (real worktree, no edits):
- Backend `-p no:tach --ignore=tests/ui`: 455 passed. `scripts`: 111 passed. `scripts/bridges`: 91 passed.
- UI `tests/ui/test_0056_hand_over_thread_to_a_fresh_agent.py`: 8 passed (30 s).
- Mutation checks on `git archive` copy under $TMPDIR (real worktree untouched): (a) timeout branch forced off -> `..._times_out_after_the_configured_timeout` fails; (b) stop_listening no longer ends the view -> `..._view_ends_when_the_old_listener_is_cleared` fails. Tests catch both.

Coverage of ADR 0056 hand-over:
- Request line, append-only: `POST /api/hand-over` appends `hand_over_request` to comments.jsonl; earlier lines are unchanged; a second request for the same pending listener reuses the open one. OK.
- Agent answer: `POST /api/hand-over/answer` appends `hand_over_answer` with `request_id`; status is derived (pending/done/timed_out) on every read. Nothing else is stored. OK.
- Timeout 5 min (Q3): `config.yaml hand_over.timeout_seconds: 300`, env override, one constant `storage.HAND_OVER_TIMEOUT_SECONDS`; the 300 value appears nowhere else in code (one test asserts it). OK.
- Onboarding command: `GET /api/onboarding?doc=` returns copyable text; UI shows it in a read-only textarea with a copy button. OK.
- Note review and stop after hand-over: the request text tells the agent to use `/api/shared-note/propose` (ADR 0041); the page shows a "review proposed note" button when answered and a proposal is pending; the old listener is cleared only by the owner click on the existing clear endpoint, labelled "skip note and stop" until the note is accepted. Matches the ADR ("stopped only after the owner accepts or skips").
- Skip paths: skip while pending, skip after timeout, silent listener gets only a stop button (ADR consequence on Silent agent). OK.
- Tests are ADR-numbered; en and pl catalog keys present.

Open limits judged:
1. pi bridge ignores `hand_over_request` (no `section_id`): pi agents show timed out after 5 min and the owner then stops them without a note. Acceptable for this task because the skip path exists and the ADR has no bridge scope; MUST be a follow-up task (bridge support), not forgotten. Non-blocking.
2. Overlap with the Stop button of `stop-agent-from-the-thread` (`[data-hand-over-stop]` vs that task's stop): both call `POST /api/listeners/clear`. Real merge conflict risk in `_template/doc.html` (version 101, both tasks touch the thread header). Non-blocking here; the merge agent must keep one stop control and one version number. Recommend merging stop-agent first, then rebasing this task.
3. No owner marker on `POST /api/hand-over` and the clear call: ADR 0057 is still pending; same state as the sibling endpoints. Non-blocking; ADR 0057 task must cover `/api/hand-over`. Note `/api/hand-over/answer` is an agent endpoint and must stay unmarked.

Findings (all non-blocking):
1. The onboarding command names `/api/instructions`, which does not exist on this branch (comes from `edit-agent-instructions-in-the-ui`). Until that merges, a fresh agent gets a 404 link. The task's last acceptance bullet (active agent instructions) is only met after that merge. Merge order: instructions first, or add a check at merge.
2. The onboarding base URL comes from `request.base_url`; behind a path-prefix proxy the command may carry the wrong prefix. Low risk; mention in follow-ups.
3. Stop after hand-over is a manual owner click, not enforced by the hub. This follows the ADR text; fine.
