# Code review 2: remove-sent-stale-time-limit (commits 2ae1f0e, 90f9354)

Verdict: APPROVED

## Checks (agents/REVIEW_CODE.md)
- Comments in code: none added. The v101 history block grew by 2 lines (template history, allowed).
- Magic constants: the rework adds none to the template. New UI test uses named constants (MIN_TEXT_CONTRAST, PAGE_BACKGROUND_CHANNEL, WAIT_MS). Config key stays removed.
- Docs in sync: ADR 0017, ui-inventory.md, CONTEXT.md, task file all carry the new wording and the amber-800 / sending-only opacity rule. coop-api.md: no API change. architecture.md: unchanged since round 1, still correct.
- Test names carry ADR number 0017. Old stale test file removed.
- Round-1 code findings: 1 (ADR bullet wrapped) fixed; 2 (duplicate config assert) fixed; 3 no action needed.
- Runs: backend 448 passed, scripts 111 passed, UI 6 + 2 passed.

## Findings (all nit, non-blocking)
1. tests/ui/test_0017_sent_comment_has_no_time_limit.py: `linear()` divides by `PAGE_BACKGROUND_CHANNEL`, which is really the maximum channel value (255) and also the white background. Name it `MAX_CHANNEL` (or keep two names). The blend formula is correct.
2. Long lines: the adr/0017 bullet "A comment with Send status `sent` ...", the agents/ui-inventory.md bullet "No time limit for `sent`", CONTEXT.md line 136, the template v101 history line. Wrap to match neighbours.
3. `isPending && entry.status === "sending"` (opacity) is clear; a short named predicate would read better than the inline condition. Optional.
