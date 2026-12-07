# Feature review 1: remove-sent-stale-time-limit (commit 2ae1f0e)

Verdict: APPROVED

## Checks
- Owner decision ("sent stays sent until the agent reads it"): met. Template v101 removes isStaleSent, sendStatusOf, scheduleStaleCheck, retryStaleSent, discardStaleSent and the stale branch; the only label left for `sent` is "sent, waiting to be read". `data-send-status` is now `entry.status`.
- Other states unchanged: `sending`, `failed`, "retry now", "copy text", backoff untouched in the diff.
- Old stored entry with `sentAt`: restoreOutbox destructures only known fields; the entry loads as `sent` (UI test seeds `sentAt` one year old). Passes.
- Old config key: pydantic ignores the extra key; test `test_outbox_config_ignores_the_removed_sent_stale_key` passes.
- Tests: backend 448 passed, scripts 111 passed, UI file 4 passed.
- Mutation (on `git archive` copy in $TMPDIR/mut, real worktree untouched): changing the sent label to "sent, but not read by the agent yet" makes `test_old_sent_entry_stays_sent_without_stale_label_or_actions` fail (1 failed, 3 passed). The test guards the behaviour.

## Retry and discard removal for `sent` (judgement)
Right, with one small caveat.
- `sent` is set only in deliverPending after `response.ok`, that is, after the hub acked and stored the comment. A page closed mid-flight leaves the entry as `sending`; persistOutbox writes non-`sent` as `failed`, so on load it is retried (idempotent on `id`). So a `sent` entry whose POST never reached the hub cannot occur.
- Old stale state exposed "retry" (an idempotent no-op on a stored id) and "discard" (hides a stored comment from its author; it stays in comments.jsonl). Neither recovers text, so no text is lost by removing them. Consistent with ADR 0017 (text kept until landed; nothing posted without need).

## Findings
1. (low, non-blocking, for the owner to know) An entry that never lands has no way out. Cases: the hub lost data after the ack (restore from backup), or the doc was removed. Before, "retry" could re-post it; now the entry stays in localStorage forever and shows "sent, waiting to be read". This matches "niech wisi w nieskończoność". No change requested; ADR amendment is Proposed, so the owner can still weigh it.
