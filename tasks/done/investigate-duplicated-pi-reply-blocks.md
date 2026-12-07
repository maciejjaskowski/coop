---
ui_principle: No ghosting
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: high
---

# Investigate why one pi answer shows up as several blocks (thinking, a second note, the real answer)

## Problem
The owner reports (coop doc `decisions`, comment 4742274d, 2026-12-06) that one question to pi produces three separate things in the thread:
- a "thinking" status entry from claude,
- a second entry that holds an analysis and is also a reply in the section,
- a third entry that holds the real answer.
The same analysis appears twice, once in English and once in Polish, and the older block is shown with a struck-through part. The reader cannot tell which block is the final answer.
The screenshot is in the coop doc upload `204bdbd1ca11437f8a007780bf4c28ad.png`. It contains work data, so do not copy it into the repository.

## To find out
- Which code path posts each block: the bridge `working` reply, the `send` reply, pi tool calls that call `/api/reply` itself, or the skill prompt in `scripts/bridges/pi_skill_prompt.md`.
- Whether pi replies through the hub API during the turn AND the bridge posts the final text again (double reply).
- Whether the struck-through text is a real edit (history) or a rendering bug.
- Whether a "thinking" block should be replaced by the answer instead of staying next to it.

## Acceptance
- A written finding with log lines (`~/interactive-docs-data/pi-bridge.log`) and the comment ids for one reproduced case.
- A follow-up fix task with a test, or a fix here if it is small.
- One question gives one status entry that turns into one answer.

## Implementation

### Findings
One question to pi produced up to four hub entries, from two code paths:
1. `scripts/bridges/pi_skill_prompt.md` tells pi to post its reply with `POST /api/reply`. Pi does so with `curl` in a `bash` tool call. That is the real answer (the "analysis" block).
2. When the turn ends, `daemon._handle_line` posts the bridge's own replies again: the thinking text (`kind="thinking"`, ADR 0047) and the final assistant text. The final text is pi's closing narration ("I posted the analysis as a reply in the doc's general section. I counted about 95 ..."), which summarises the reply from step 1. This is the double reply.
3. The `working` reply (empty text, `comment_state="working"`) adds no reply entry; it only sets the comment state.

Evidence, from the local hub data (read-only), doc `knowledge-1-2`, section `general`, replies in order:
- `faf49edc` 12:52:50 pi's own post (the analysis)
- `4e7f2577` 12:53:01 `kind=thinking` (bridge)
- `ac32fad4` 12:53:01 "I posted the analysis as a reply ... I counted about 95 Wolver..." (bridge, final text)
Bridge log `~/interactive-docs-data/pi-bridge.log`: `13:53:01,612 doc knowledge-1-2: send timing total=79.860s` then two `POST /api/reply 200` at 13:53:01,636 and 13:53:01,648 (thinking, final). Pi's own post comes from the pi subprocess, so it is not in the bridge log. The same pattern is in `pi-bridge-smoke-test` (`3d325cdd`: "I need the doc slug.I posted a one-sentence greeting ...", where the missing blank line between blocks is the older join bug, already fixed by `REPLY_BLOCK_SEPARATOR`).

Not our code, or not reproduced:
- Struck-through text: replies are append-only (`/api/reply` only appends to `replies`), so no reply is edited by the bridge. A struck-through part is a rendering matter (markdown `~~`, or an old section html version) and needs the UI task to look at the screenshot; not reproduced here.
- Same analysis in English and Polish: pi wrote it twice itself (its own reply in one language, its closing narration in the other). The bridge posts verbatim and never translates.
- The "thinking" block staying next to the answer is by design in ADR 0047 (collapsed `kind=thinking` reply).

### Fix (small, in our code)
- `bridges.base.BridgeReply` gets `posted_own_reply` (default False).
- `PiRpcBridge._collect_reply` sets it when a `bash` tool call whose command mentions `/api/reply` ends without `isError` (`tool_execution_start`/`tool_execution_end`, matched by `toolCallId`).
- `PiBridgeDaemon._handle_line`: when `posted_own_reply`, posts no thinking and no final text; it only sends `comment_state="answered"`. Other turns are unchanged.
- ADR 0044 got a `Proposed` amendment.

### Tests
- `scripts/bridges/test_pi_rpc.py::test_reply_posted_by_pi_itself_is_reported` (5 cases, fake pi stream).
- `scripts/bridges/test_daemon.py::test_a_turn_where_pi_replied_itself_gives_one_answer_and_no_duplicate_blocks` (real hub app, pi's own post through `/api/reply`). Both were red before the change.
- `.venv/bin/python -m pytest -q -p no:tach scripts/bridges`: 60 passed.

### Open questions and limitations
- Detection is by command text. A reply posted through another tool than `bash` (or a command that hides the path) is not seen, so that turn still shows the narration.
- A `curl` that exits 0 with an HTTP error is counted as posted.
- When pi posts itself, its thinking is dropped. Option for a follow-up: pass `comment_id` to pi in the prompt so its own reply carries it, then attach the thinking before pi's reply.
- Follow-ups: (1) UI task: check the struck-through rendering from the screenshot; (2) "one status entry that turns into one answer": render the `working` state and the answer as one entry (UI).

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED. Reports in `tasks/done/investigate-duplicated-pi-reply-blocks/reviews/`. No screenshots (backend only).
Non-blocking notes:
- A curl that exits 0 with an HTTP error counts as posted: the answer could be lost while the comment is marked `answered`. Follow-up: `check-http-status-of-pi-own-reply-post`.
- Thinking is dropped when pi posts itself (ADR 0047 allows this). Follow-up: `pass-comment-id-to-pi-so-its-own-reply-carries-it`.
- The struck-through text was not reproduced. Follow-up: `check-struck-through-text-in-pi-reply-rendering`.
- The literal `"answered"` in `daemon.py` has no constant (same as `"working"`); a shared constant is a good cleanup.
- `test_daemon.py` uses a module-level `global _HUB_FOR_FAKE_PI`; passing the client into `FakeBridge` would be cleaner.
