# Code review 1: handle-overlong-slug-on-doc-creation (HEAD f4d9e35)

Verdict: CHANGES REQUESTED (minor)

## Checks
- Full suite, sandbox off: 312 passed, 1 skipped. (In the sandbox 7 token_usage tests fail with PermissionError on socket bind; not related.)
- ty check src: passed. No code comments added. No private cross-file imports added (tests use public `storage.SLUG`).
- Config pattern: `SlugConfig` + `Config.slug` via `load_section` + `SLUG = _config.slug` matches `history`/`drafts`. Env `INTERACTIVE_DOCS_SLUG_MAX_LENGTH` follows the convention. OK.
- Call sites: every slug build goes through `storage.slugify` (routes_docs.py L242/L252 doc+group, routes_comments.py L349/L392 section, groups.py L86 group). Dedupe loop in routes_docs L257-260 appends a suffix after truncation. No path builds a slug without slugify. Consistent. OK.
- agents/coop-api.md updated and matches the code. OK.
- Task yaml front matter valid; prioritized.csv row removed; todo file moved to review.

## Findings (ranked)
1. Test quality: `test_truncated_slug_does_not_end_with_a_dash` passes WITHOUT the fix. Without truncation the slug is `a*99-b` and ends with `b`. The task note says "all fail without the change"; that is wrong for this test. Fix: make the title cut land on a separator after `max_length` chars (e.g. `"a" * max_length + " b"` gives `a*100-b`; truncation at 100 leaves no dash either, so instead use `"a" * (max_length - 1) + " b"` and assert `len(slug) == max_length - 1`, or assert the exact slug `"a" * (max_length - 1)`). Also assert it is truncated, not only dash-free.
2. Stray `tasks/review/handle-overlong-slug-on-doc-creation/.gitkeep`: NOT a convention. No `.gitkeep` exists in the tree at 56b2111; finished tasks keep only evidence/review files in their dir. Remove it (review-code-1.md in the same dir makes it unnecessary anyway).
3. Docs: coop-api.md lists the env var, but the new `slug:` config section is not mentioned in `agents/architecture.md` or an ADR (history section is in ADR 0050). Add one line to architecture.md (or note in ADR 0051) listing `slug.max_length` / `INTERACTIVE_DOCS_SLUG_MAX_LENGTH`. README has no env var listing, so nothing to update there.
4. Test magic constant: `OVERLONG_TITLE_LENGTH = 300` is a named module constant; acceptable. Speed: new tests are fast (full suite 3.9 s).
5. Low / informational: the dedupe suffix can exceed `max_length` by a few characters (documented in the task). Max 100 plus suffix stays far below 255; acceptable. A `max_length` of 0 or negative via env would produce an empty or oddly sliced slug; consider `Field(gt=0)` on `SlugConfig.max_length`.
6. Test naming: `test_overlong_slug.py` has no ADR number; other tests follow topic names too, so accepted.
