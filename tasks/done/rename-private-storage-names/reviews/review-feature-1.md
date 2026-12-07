# Feature review, round 1: rename-private-storage-names

Commit 4fea81f. Verdict: **APPROVED**

## Acceptance criteria
- Private names used by other modules are now public (write_lock, load_doc_state, state_file, read_listeners, utc_now, etc.; groups.group_actions_file, groups.append_group_event). Met.
- Search for `storage._`, `<module>._x` and `from ... import _x` in src, tests, scripts returns no hits. Met.
- Behaviour unchanged: word-level diff of src/ and scripts/ shows only renames (leading underscore dropped) plus three local-variable renames to avoid shadowing (`state_file` -> `target_path` in _write_doc_state; `comments_file` -> `path` in read_comments_lines; `_now` -> `utc_now`). Call sites match. Met.
- Full suite: `.venv/bin/python -m pytest -q -p no:tach` (outside sandbox): 300 passed, 1 skipped.

## AST guard test
tests/test_no_cross_module_private_use.py. I called `_private_uses` on four scratch files (nothing in the repo was edited): `storage._foo`, `from interactive_docs.storage import _bar`, `import interactive_docs.storage as st; st._baz`, `from interactive_docs import storage as s; s._q`. All four reported as violations. The test is meaningful.

Minor gaps (non-blocking, optional):
1. Chained access `interactive_docs.storage._x` after `import interactive_docs.storage` is not caught (value is an Attribute, not a Name).
2. Relative imports (`from .storage import _x`) are not caught; the code base uses absolute imports, so low risk.
3. scripts/ is not scanned (task notes scripts/test_collect_metrics.py reads private names of collect_metrics.py; out of scope, agreed).

## ADR text
14 ADR files, 42 changed lines. No line touching status, decision or "accepted/superseded" wording changed; edits are identifier renames only.

## _template/doc.html
One HTML comment changed (`storage._read_listeners()` -> `storage.read_listeners()`). Inside a comment; harmless.

## Findings
None blocking.
