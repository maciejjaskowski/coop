# Code review round 2: rename-private-storage-names

Commit 2634cb6 on top of 4fea81f. Verdict: CHANGES REQUESTED (one doc-only fix).

## Round-1 findings
1. adr/0041 line 40: now `load_doc_state`/`write_doc_state`. FIXED.
2. adr/0041 line 51: now `write_lock`. FIXED.
3. adr/0034 line 37: now `doc_dir`/`write_lock`. FIXED.
4. adr/0034 line 49: now `load_doc_state`, `find_target`. FIXED.
5. agents/TESTING.md line 114: now `write_lock`. FIXED.
6. routes_comments.py `post_item`: the comment that named `_find_target` was deleted (not renamed). FIXED, and it fits the "no comments in code" rule. No comment text was lost that code needs; ADR 0030 still holds the rationale.

Also fixed in the same commit: models.py docstring now says `collect_reply_ids`.

## Repo sweep (src, tests, scripts, adr, agents, _template, *.md outside tasks)
rg for every underscore name removed in the diff vs upgrade. Remaining hits are all legitimate:
- Module-private helpers still private and used only inside their own module: `_config_file`, `_latest_comment_ts`, `_listener_view` (storage.py); `_group_dir` (groups.py); `_read_actions_file` (routes_actions.py); `_state` (test-local helpers).
- `_groups/` directory name (data path), not a symbol.
- `scripts/collect_metrics.py` own `_latest_comment_ts` and its test: out of scope (not `interactive_docs`), as in round 1.

One stale name remains:
- `adr/0025-src-layout-module-split-tach.md:60` still says `_append_group_event` ("e.g. `_append_group_event` today"). The function is now `groups.append_group_event`. Change to `append_group_event`. Same class as round-1 findings 1-5.

## New task
- `tasks/todo/harden-private-use-guard-test.md`: valid front matter (ui_principle, adr, findings, severity), clear Problem, three testable acceptance criteria that match the real gaps from round 1 (chained access, relative imports, scripts/), plus a "failing sample per case" criterion. OK.
- `tasks/prioritized.csv`: one row appended at the end (`harden-private-use-guard-test`), no trailing-format problem, file exists in tasks/todo. OK. (The diff vs `upgrade` also shows other row changes; those come from `upgrade` moving ahead, not from this branch. Diff HEAD~1..HEAD shows only the one added row.)

## Tests
`.venv/bin/python -m pytest -q -p no:tach`, run outside the sandbox: 300 passed, 1 skipped, 0 failed. This confirms the 7 round-1 failures were sandbox-only.

## Required action
Fix `adr/0025-src-layout-module-split-tach.md:60`, then APPROVED. No code change needed.
