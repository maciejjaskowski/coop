# Feature review 1: handle-overlong-slug-on-doc-creation (HEAD f4d9e35)

Verdict: APPROVED (with two low-severity notes)

## Acceptance criteria
- "Clean 400 or truncate the slug": MET. The criterion allows truncation. Chosen design (slug.max_length=100, env INTERACTIVE_DOCS_SLUG_MAX_LENGTH, trailing dashes stripped) is valid and nicer for the user than a 400.
- "No 500 for any title length": MET at the default. A 330-char title gives 200 and a 100-char slug. A 400-char title gives 200.

## Live checks (throwaway hub, port 8293, own temp data dir, stopped by PID; hub 8161 untouched)
- 330-char title: 200, slug 100 chars.
- Emoji-only and CJK-only title: 400 "title produced an empty slug" (pre-existing behaviour, clean).
- Title that cuts at a dash (99 x "a" then " b" ...): 200, slug is 99 "a" with no trailing dash.
- Two long titles, same 100-char prefix: slugs `...-sh`, `...-sh-2`, `...-sh-3` (dedupe works; 102 chars).
- End to end with the `-2` slug: GET /<slug>/doc.html 200, /api/state 200, POST /api/comment 200, GET /api/comments lists it, POST /api/docs/archive 200, appears in archived=1 and not in archived=0.
- Section titles (`sec ` x100): id 100 chars, second one gets `-2`. Works.
- Group (`grp ` x80): group slug 100 chars; /api/groups and doc listing by that group work.
- Env override MAX_LENGTH=20: slug `abcdefghij-klmnopqrs` (20). Works.
- Filesystem: with default 100 + dedupe suffix, names stay far below 255.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach` (sandbox disabled, ports needed): 312 passed, 1 skipped. (In the sandbox 7 unrelated tests fail with socket PermissionError; not a code issue.)
- Mutation (temp copy, truncation removed): 3 of 4 new tests fail; `test_truncated_slug_does_not_end_with_a_dash` PASSES, so the claim "all 4 fail without the change" is not exact. With truncation kept but `.strip("-")` removed, that test fails, so it does guard the strip. It is vacuous only against full removal. Not a defect.

## Findings (ranked)
1. LOW: No validation of INTERACTIVE_DOCS_SLUG_MAX_LENGTH. Set to 300, a 400-char title returns 500 again ("File name too long"). Set to 0 or negative gives wrong/empty slugs (negative slices from the end). Suggest clamping or a pydantic bound (e.g. 1..200) in SlugConfig. Operator-only setting, so not blocking.
2. LOW: Different long titles with the same first 100 slug chars share a base slug and get `-2` ordering suffix, so slug no longer reflects the title end. Expected trade-off of truncation; the task file already notes the suffix limitation. Doc ADR/API note is enough.
3. INFO: Review side effect: copying the worktree and running `git checkout` in a temp copy triggered a post-checkout `pre-commit install` message. No repo change from this review besides this report.

No commits made. Only this report written.
