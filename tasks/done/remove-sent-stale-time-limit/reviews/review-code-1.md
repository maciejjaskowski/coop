# Code review 1: remove-sent-stale-time-limit (commit 2ae1f0e)

Verdict: APPROVED

## Checks (agents/REVIEW_CODE.md)
- Comments in code: none added. The only comment text is the template history block (v101 entry), allowed.
- Magic constants: none added; `sent_stale_after_ms` removed from config.yaml and OutboxConfig. UI test constants are named.
- Docs in sync: agents/architecture.md (index line 17 notes the new Proposed amendment), agents/ui-inventory.md (stale bullet replaced), CONTEXT.md (Send status, `stale` removed). agents/coop-api.md needs no change (no API change; its "stale" hits are about `since_id`). Verified by `rg -n "stale|sent_stale|sentAt"`: remaining hits are unrelated, the v81 history block, the v101 history block, and tests that assert absence.
- ADR 0017: new amendment "no time limit for sent comments" is marked "Status: Proposed, pending human acceptance". Good.
- Test names: tests/ui/test_0017_sent_comment_has_no_time_limit.py and the extended tests/test_0017_comment_idempotent_client_id.py carry the ADR number. The old test_0017_stale_sent_comment.py is removed.
- Runs: backend 448 passed, scripts 111 passed, UI file 4 passed.

## Findings (all low, non-blocking)
1. adr/0017-optimistic-client-side-echo.md: the edited bullet "A `sent` comment has a time limit (...)" is now one very long first line; wrap it like the surrounding lines. It also still describes the old behaviour in full under an Accepted-status ADR (acceptable, the amendment supersedes it, and the pointer is there).
2. tests/test_0017_comment_idempotent_client_id.py `test_outbox_config_defaults_come_from_config_yaml`: the two new asserts (`hasattr` and `model_fields`) say the same thing; one is enough.
3. UI test `STALE_WORDING`/`STALE` constants name the removed concept; that is intended for absence checks, no rename needed.
