# Code review 2: add-priority-field-and-generate-prioritized-csv

Verdict: APPROVED.

Checked at commit 2bd4787 against agents/REVIEW_CODE.md. Tests (616 non-UI, 172 scripts, 117 bridges) and `tach check` pass; `--check` exits 0.

## Round-1 findings
1. No comments in the script: accepted in round 1; names are clear.
2. Module docstring in the test: unchanged, nit.
3. Strict preamble parsing: acceptable.
4. Header dropped by position: fixed. `read_existing_order` now skips rows equal to `CSV_HEADER`; new test `test_existing_order_skips_the_header_by_value_not_position`. Mutant (`[1:]`) is killed twice (1 test fails each run).
5. Repository priority test re-implements parsing: fixed. It calls `gen_prioritized_csv.read_priority`; the module is imported at top.
6. Docs: `agents/dev-practices.md` "Task priority" matches the human decision and the code (order, blocked last, generated CSV).
7. Stale branch: merged `upgrade`; todo set and CSV agree.

## Mutation checks (unique temp dir, each twice)
- Header skipped positionally: 1 failure, twice.
- Blocked sorted first: 3 failures, twice.
