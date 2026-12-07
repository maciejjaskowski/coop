# Code review 1: add-priority-field-and-generate-prioritized-csv

Verdict: APPROVED (low nits only).

Checked at commit 65c0676 against agents/REVIEW_CODE.md. Tests, `scripts`, `scripts/bridges`, `tach check` pass. Three mutants (blocked first, `--check` always OK, unknown priority accepted) are killed twice each.

## Findings (all low, none block)
1. No comments in the script. Names are clear. No magic constants: header, delimiter, key, order, exit codes are named. Paths default to the repository layout; `--todo-dir` and `--csv` serve tests. config.yaml is not needed for a dev script.
2. `scripts/test_gen_prioritized_csv.py` starts with a module docstring. Nit.
3. Preamble parsing is strict and line based: an unterminated preamble holding `priority` is accepted; a UTF-8 BOM gives "no yaml preamble". CRLF works (`splitlines`). Acceptable.
4. `read_existing_order` drops the header by position (`[1:]`). A CSV without header loses its first task position. Low; the CSV is generated.
5. `test_every_repository_todo_file_has_an_allowed_priority` re-implements parsing (`split("---")`); reuse `read_priority`. Low.
6. No ADR applies (adr: none). `agents/dev-practices.md` "Task priority" matches the code. architecture.md and coop-api.md are not affected.
7. Branch is stale versus `upgrade`; see feature review 1 for the todo reconciliation.
