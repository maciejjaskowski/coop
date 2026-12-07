# Code review 1: validate-tag-request-id-format-on-the-hub (c5bfe9d)

Verdict: APPROVED

Checked per agents/REVIEW_CODE.md.

1. Code comments: the diff adds none. (The old `# User-settable status stickers...` block in `set_tags` is pre-existing, untouched.) OK.
2. Magic constants: none. Uses `storage.is_valid_comment_id`; the pattern and 64 limit are the named constants `COMMENT_ID_PATTERN` and `COMMENT_ID_MAX_LENGTH` (storage.py:50-51). The test uses those names, not literals. Same style as the existing `/api/comment` code.
3. Cross-module private use: none. `check_no_cross_module_private_use.py` passes. `is_valid_comment_id`, `COMMENT_ID_PATTERN`, `COMMENT_ID_MAX_LENGTH` have no underscore, so they are public API.
4. Docs: agents/coop-api.md Tags section matches the code (format, empty, non-string, null/absent, 400 body). architecture.md has no flag for this; no change needed.
5. ADR-numbered test: `tests/test_0044_tag_request_id_format_validation.py` matches ADR 0044 and sits beside `test_0044_comment_id_format_validation.py`.

## Pyright diagnostics in the new test
Env noise. `storage.COMMENT_ID_MAX_LENGTH` and `storage.COMMENT_ID_PATTERN` exist in `src/interactive_docs/storage.py` (lines 50-51), committed in HEAD. Same names are used by the sibling 0044 test. `pytest` imports fine in `.venv` (`.venv/bin/python -c "import pytest"` ok). There is no pyrightconfig and no pyright in `.venv`, so the editor most likely uses another interpreter or a stale cache that has an older `interactive_docs` and no pytest. Fix: point the editor at `.venv/bin/python`. Not a code change.

## Hooks
- `.venv/bin/ty check src scripts`: All checks passed.
- `.venv/bin/tach check`: All modules validated.
- `check_adr_test_coverage.py` and `check_no_cross_module_private_use.py`: pass (ADR coverage output is a warning list of other ADRs).
- Full suite: 425 passed.

## Findings
None blocking.
- (nit, optional) `is_valid_comment_id(comment_id)` has no type annotation (pre-existing); `Any`-typed `SetTagsRequest.id` is the reason this route can call it safely. Fine under strict ty.
