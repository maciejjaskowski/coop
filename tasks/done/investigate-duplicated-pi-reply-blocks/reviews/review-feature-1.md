# Feature review 1: investigate-duplicated-pi-reply-blocks (commit 8f3eb7f)

## Does the fix remove the duplicate?
Yes, for the main case. When pi posts through `curl .../api/reply` in a `bash` call that ends without `isError`, the bridge sets `posted_own_reply`. The daemon then posts no thinking reply and no narration. It sends only an empty-text reply with `comment_state="answered"`. The daemon test uses the real hub app and shows exactly one reply (pi's own) and `agent_state == "answered"`.

## Root cause
Credible. The read-only bridge log check agrees with the task note. At 13:53:01,612 the log has `send timing total=79.860s` for doc knowledge-1-2. Two `POST /api/reply 200` follow at 13:53:01,636 and 13:53:01,648. Those are the bridge's thinking and final posts. Pi's own post comes from the pi subprocess and is not in the bridge log, as the note says. The skill prompt does tell pi to reply through `POST /api/reply`. The English/Polish repeat (pi's own wording) and the struck-through text (UI) are reasonable but not reproduced; they are rightly left to a UI follow-up.

## Answered state
Correct. The "working" reply already uses empty text plus `comment_state` with `comment_id`, so the empty "answered" reply follows an existing pattern. The test confirms no extra reply entry is created.

## Regression for turns without own post
None found. Without a matching tool call `posted_own_reply` is False, and the daemon takes the old path (thinking, then final text). Cases `no-tool-calls`, `other-command`, `not-a-bash-tool`, `failed-reply-call` pass. Full suite: 326 passed, 1 skipped. `scripts/bridges`: 60 passed.

## Limitations
- Detection by command text: acceptable. A miss gives the old behaviour (a duplicate), not data loss. The skill prompt tells pi to use curl, so `bash` is the expected path.
- A curl with an HTTP error counts as posted: acceptable but the riskiest. The failure mode is worse than a duplicate: the answer could be lost while the comment is marked `answered`. Suggest a follow-up (`curl -f`, or check the tool output status). Not blocking.
- Thinking is dropped when pi posts itself: this does not violate ADR 0047. That ADR makes `kind=thinking` an optional extra reply, and a turn with no thinking posts only the final reply. It does not require thinking every turn. It is a loss for that turn only; the task note gives a follow-up path (pass `comment_id` to pi). Acceptable if that follow-up is filed.

## Other
The ADR 0044 amendment is "Proposed". The mutation check passed (see the code review).

Verdict: APPROVED
