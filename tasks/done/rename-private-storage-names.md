---
ui_principle: Code quality
adr: []
findings: []
severity: low
---

# Make shared storage names public

## Problem
Other modules use the private names `_write_lock` and `_read_listeners` (and similar) from `storage.py`, about 30 sites. A leading underscore says "private", so this breaks `agents/dev-practices.md` and hides the real module boundary.

## Acceptance criteria
- [ ] Each private name that other modules use is either renamed to a public name or replaced by a proper function in `storage.py`.
- [ ] No module imports or reads a `_name` from another module (check with a search for `storage\._` and `from .* import _`).
- [ ] Behaviour does not change; the full suite stays green.

## Test plan
- Backend suite: existing tests run unchanged, except for renamed imports.
- Add one check (grep-style test or pre-commit rule) that fails on cross-module private use, if cheap.

## Notes
- Names come from `CONTEXT.md`.
- Seen in review of `agent-liveness-and-per-comment-status`.

## Implementation
- Renamed every `storage.py` name used by other modules to a public name (drop the leading underscore): `write_lock`, `load_doc_state`, `write_doc_state`, `state_file`, `comments_file`, `actions_file`, `doc_dir`, `slugify`, `find_target`, `read_listeners`, `template_version`, `token_usage_source`, `shared_note_snapshot`, `record_agent_write_metric`, and the rest of the ~30 names. `_now` became `utc_now` (plain `now` would shadow locals).
- Also made `groups.group_actions_file` and `groups.append_group_event` public (used by `routes_actions.py` and `routes_docs.py`).
- Updated call sites in `src/`, `tests/`, `scripts/`, comments, and ADR text that quoted the old names. Two locals in `storage.py` that shadowed the new function names were renamed.
- Added `tests/test_no_cross_module_private_use.py` (AST check): fails if a source or test file reads `_name` from an imported `interactive_docs` module or imports a `_name` from it.
- Tests: full backend suite 299 passed, 1 skipped (pre-existing skip). Existing tests unchanged except renamed names.
- Open questions / limitations: `scripts/test_collect_metrics.py` still reads private names of `collect_metrics.py` (a script under test, not `interactive_docs`); out of scope.
- Known gaps of the guard test: it does not catch chained access such as `interactive_docs.storage._x`, it does not see relative imports (`from .storage import _x`), and it does not scan `scripts/`. Follow-up: `harden-private-use-guard-test`.

## Review
Round 1: feature reviewer APPROVED; code reviewer CHANGES REQUESTED (6 stale old names in ADR 0041, ADR 0034, `agents/TESTING.md` and a comment in `routes_comments.py`). Round 2: code reviewer CHANGES REQUESTED (1 stale name, `adr/0025:60`); fixed in 1065e43 and verified with `rg`. No third review round (orchestrator decision: one-line doc fix). UI reviewer skipped (pure refactor, no UI change; only a comment in `_template/doc.html`). Reports in `tasks/done/rename-private-storage-names/reviews/`.
- Non-blocking notes: the guard test does not catch chained access (`interactive_docs.storage._x`), relative imports, or `scripts/`; `scripts/test_collect_metrics.py` still reads private names of `collect_metrics.py` (out of scope). Follow-up: `harden-private-use-guard-test` (stays queued in `tasks/prioritized.csv`).
- Tests in the sandbox: 7 `test_token_usage.py` tests fail because of the sandbox only; outside the sandbox the full suite is green.
- Before the merge, `upgrade` was merged into the task branch (b3cff15). New test code from `set-default-history-limit-200` in `tests/test_0050_history_and_version_search.py` used the old private names (`_load_doc_state`, `_write_doc_state`, `storage._load_section`); changed to the public names. `tasks/prioritized.csv` kept both sides.
- Merged into `upgrade` with `--no-ff` (054e9cc).
