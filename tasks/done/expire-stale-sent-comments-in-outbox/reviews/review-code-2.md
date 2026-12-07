# Code review, round 2: expire-stale-sent-comments-in-outbox (rework ffefbc5)

Checked against `agents/REVIEW_CODE.md`. Backend 349 passed.

## Round-1 findings
1. `STALE_CHECK_MARGIN_MS`: FIXED. Removed; `scheduleStaleCheck` uses `setTimeout(refreshOutboxView, remaining)` and `isStaleSent` uses `>=`, so the timer fires exactly at the limit.
2. `MS_PER_SECOND` in the template: FIXED. Key renamed to `outbox.sent_stale_after_ms`; `sentStaleAfterMs()` removed. `rg` finds no `STALE_CHECK_MARGIN`, `MS_PER_SECOND` or `sent_stale_after_seconds` in code, config, ADR or docs. (`MS_PER_SECOND = 1000` remains in the UI test file only, as a unit conversion in test code: acceptable.)
3. CONTEXT.md `stale`: FIXED. Send status lists `stale` (a `sent` entry older than `outbox.sent_stale_after_ms`; retry or discard). Wording nit, not blocking: "`failed` (...) or `sent` (...) or `stale`" should use a comma before the last item.

## Consistency
- `config.yaml` = 900000; `OutboxConfig.sent_stale_after_ms: int`; config tests use the new key; env override test passes.
- ADR 0017 amendment names `outbox.sent_stale_after_ms` (default 900000), still under Proposed. `agents/ui-inventory.md` and the task file match.
- No comments in new code; no new magic constants in the template (button classes are styling). Escaping via `data-pending-id` unchanged.

Verdict: APPROVED
