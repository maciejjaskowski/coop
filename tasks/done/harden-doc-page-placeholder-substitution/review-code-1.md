# Code review 1: harden-doc-page-placeholder-substitution (HEAD 388648e)

Verdict: CHANGES REQUESTED (two small items; no blocker for behaviour)

Suite: `.venv/bin/python -m pytest -q -p no:tach` -> 312 passed, 1 skipped (sandbox disabled; inside the sandbox 7 token_usage tests fail with PermissionError on socket bind, not related). New tests run in 0.08 s.

## Findings (ranked)

1. MEDIUM - Slug check is placed too late. In `serve_doc_html` (routes_docs.py) the `DOC_SLUG_PATTERN.fullmatch` guard runs after `load_doc_state(slug)` and after the template file read. A hostile slug should be rejected before any disk access. Move the guard to the first line of the function (before `load_doc_state`). Behaviour stays the same; test 3 still passes.

2. LOW - Placeholder names are written twice. `DOC_PLACEHOLDER_PATTERN` (routes_docs.py:23) hard-codes the five names, and `placeholder_values` lists the same five keys. Adding a sixth placeholder to one place and not the other fails silently (the placeholder stays raw). Build the pattern from the dict keys, or move the dict build to a helper and compile from `"|".join(map(re.escape, values))`. Also line 23 is over 100 characters.

3. LOW - The slug charset is defined in two places in storage.py: `re.sub(r"[^a-z0-9]+", ...)` in `slugify` and the new `DOC_SLUG_PATTERN = [a-z0-9-]+`. The new constant also sits between two functions, while other regex constants (`_SAFE_AGENT_ID_RE`, `_TEMPLATE_VERSION_RE`) are at module top. Move it to the top constants block. Optional: add a comment-free single source (for example derive the `slugify` negation from one charset constant). Not required.

4. LOW - Test quality notes (tests/test_harden_doc_page_placeholder_substitution.py). Tests 1-3 test real behaviour and fail without the fix (the old chain re-substitutes the title). Test 4 only fails without the fix because `storage.DOC_SLUG_PATTERN` is missing (AttributeError); it checks `slugify` output against the new constant, which is a weak guard but acceptable. Test 2 duplicates test 1 for `{{OUTBOX_CONFIG}}`; its count comparison is the more useful check. No test that a valid slug is still served beyond the others (covered implicitly). Speed budget fine.

## Checked and OK
- No code comments added; no magic strings beyond the named constants; no private cross-file imports (`storage.DOC_SLUG_PATTERN` is public, no underscore); `routes_docs` already depended on `storage`, so tach boundaries are unchanged. Types: `placeholder_values` is `dict[str, str]`, lambda returns str; no ty problem seen.
- Behaviour: single `re.sub` with a callable replacement, so substituted values (title, JSON config) are never re-scanned and backslashes in values are not interpreted as group references. Correct.
- Slug 404: `safe_name` blocks only `/`, `\`, `.`, `..`, so a directory name like `x";...;"` passed before; now 404. Correct and matches the acceptance criterion "rejected".
- ADR 0051 edit is accurate (one bullet, status line unchanged). It names the task and says 404.
- agents/coop-api.md edit is accurate (one pass, literal placeholder in title, 404 outside `[a-z0-9-]`).
- No duplicate slug validation elsewhere: `slugify` generates, `safe_name` guards traversal; the new check is the only charset check on the read path. Other slug-taking routes (for example `/api/docs/{slug}/...`) are not covered, but they do not substitute into HTML; out of scope.
- Task yaml values valid: `ui_principle: Safe rendering`, `adr` list path exists, `severity: low`, `findings: []`. Task file moved todo -> review and removed from `tasks/prioritized.csv`. Template not changed, so no version bump needed.
