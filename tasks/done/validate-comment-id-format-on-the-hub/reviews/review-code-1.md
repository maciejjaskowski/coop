# Code review 1: validate-comment-id-format-on-the-hub (751b48e)

Checks (agents/REVIEW_CODE.md)
- Code comments: none added. OK.
- Magic constants: max length is the named constant `COMMENT_ID_MAX_LENGTH`, used in the pattern and tests. Not in config.yaml, but it is a format constant like `DOC_SLUG_PATTERN`, not a tunable. Acceptable.
- Docs sync: `agents/coop-api.md` states format, 400 body, and the ADR 0044 reason. In sync. `architecture.md` flags: no new flag.
- Private imports: routes_comments uses public `storage.COMMENT_ID_PATTERN`; tests import public names. OK.
- Test name: `tests/test_0044_comment_id_format_validation.py` matches ADR 0044. OK.
- Regex: `fullmatch` with explicit ASCII classes; trailing newline and unicode digits refused (probed). OK.
- Mutation check on archive copy: refusal tests fail on assertions (5 of 5), not at collection. OK.
- Suites: backend 380, scripts 111, bridges 91 all passed.

Findings
1. BUG: `storage.COMMENT_ID_PATTERN.fullmatch(comment["id"])` raises `TypeError` for non-string `id` (number, bool, list, object, float): HTTP 500. `PostCommentRequest` allows extras untyped. Guard with `isinstance(..., str)` (or a small `storage.is_valid_comment_id(value)` helper that also hides the pattern) and test it.
2. Style: the check sits after the doc slug check and before `setdefault`; fine. Consider a helper `is_valid_comment_id` in storage to keep route thin and make the type guard testable (optional).
3. Test gaps: no non-string id cases; no trailing-newline case.

CHANGES REQUESTED
1. Fix the 500 for non-string `id`.
2. Add tests for non-string ids and a trailing newline.
3. (Optional) helper function instead of a bare pattern in the route.
