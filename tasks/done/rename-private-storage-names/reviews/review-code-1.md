# Code review round 1: rename-private-storage-names

Commit 4fea81f vs upgrade. Verdict: CHANGES REQUESTED (small, doc-only fixes).

## Checked and fine
- Renames are mechanical and consistent. `utc_now` is a good name (plain `now` would shadow locals). No new shadowing: the two locals in `storage.py` (`state_file` -> `target_path`, `comments_file` -> `path`) were renamed correctly.
- No new comments added to code; only existing comments updated to the new names.
- No magic constants added.
- Cross-module private use: none left in src/tests (grep for `storage._`, `from ... import _x`). `_metrics_write_lock`, `_template_version_cache_*` are storage-internal, fine.
- New test `tests/test_no_cross_module_private_use.py` is valid for the repo's absolute-import style (`from interactive_docs import ...`). It does not cover relative imports (`from .storage import _x`); none exist today, so low risk.
- ADR edits that were made only swap quoted identifiers; meaning is unchanged.
- Tests: 293 passed, 1 skipped, 7 failed in my sandboxed run. All 7 are in `tests/test_token_usage.py` with `PermissionError: Operation not permitted` (sandbox network/socket), not related to the rename. Implementer reports 299 passed unsandboxed; please confirm that run in the final check.

## Findings (must fix: missed call sites in docs/comments)
1. `adr/0041-shared-note-propose-sidecar-diff-review.md:40` still says `` `storage.load_doc_state`/`_write_doc_state` `` -> `write_doc_state` (half-renamed line).
2. `adr/0041-shared-note-propose-sidecar-diff-review.md:51` still says `` `_write_lock` `` -> `write_lock`.
3. `adr/0034-notes-json-agent-invisible.md:37` `` `DATA_DIR`/`_doc_dir`/`_write_lock` `` -> `doc_dir`/`write_lock`.
4. `adr/0034-notes-json-agent-invisible.md:49` `` (`_load_doc_state`, `_find_target`, etc.) `` -> `load_doc_state`, `find_target`.
5. `agents/TESTING.md:114` `` `_write_lock` concurrency test `` -> `write_lock`.
6. `src/interactive_docs/routes_comments.py:387` comment mentions `_find_target` -> `find_target`.

After fixing, re-run: `rg -n "\b_(write_lock|load_doc_state|write_doc_state|find_target|doc_dir|slugify|now|read_listeners|token_usage_source|template_version)\b" -g '!tasks' -g '!.git' .` and expect no hits in code, ADRs, agents/.

## Notes (no action)
- agents/coop-api.md and agents/architecture.md: no stale private names found by grep.
- `scripts/test_collect_metrics.py` still reads private names of `collect_metrics.py`; out of scope (not `interactive_docs`), as the implementer noted.
