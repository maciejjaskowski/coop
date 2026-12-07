# Code review 1: contain-wide-content-in-columns-row (5a7df44)

Verdict: CHANGES REQUESTED

## Findings
1. (Blocking, trivial) `tests/ui/test_contain_wide_content_in_columns_row.py:26`: `def wide_table_html(_title)` never uses its parameter. The editor flags it. Other tests use `lambda _title:` (same smell, but not in this diff). Fix: make the parameter earn its place, for example render `<caption>{title}</caption>` in the table, or give `seed_doc` a way to take a fixed HTML string. Do not keep an unused name.
2. (Non-blocking) No code comments in the test. Good. The `doc.html` v88 note is a changelog block in the established template header style, so it is acceptable.
3. (Non-blocking) Magic values: the test uses named constants for all sizes, selectors and the tolerance. No config.yaml need (test-only values). OK.
4. (Non-blocking) `agents/coop-api.md`: no API change in this diff, so in sync. `agents/architecture.md`: no ADR, no flag change (`adr: none`). OK.
5. (Non-blocking) Test file name has no ADR number; the task has `adr: none`, so no ADR-name match is needed.
6. (Non-blocking) `.prose` with `overflow-x-auto` also computes `overflow-y: auto`. Content that spills out vertically (box shadows, focus rings, negative margins) is clipped. No such case seen in the live check. Keep in mind for later content types.

## Checks run
- `tests/ui/seeding.py` exists and the test runs: 3 passed.
- Mutation on `git archive` copy: 2 of 3 fail without the fix.
- Backend, scripts, scripts/bridges: pass (7 token_usage socket errors are sandbox only; pass when sandbox is off).
