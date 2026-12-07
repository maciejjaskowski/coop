# Code review 2: harden-doc-page-placeholder-substitution (HEAD 0c162a2)

Verdict: CHANGES REQUESTED (two small items, no behaviour problem)

Suite: `.venv/bin/python -m pytest -q -p no:tach` -> 312 passed, 1 skipped (sandbox disabled).

## Round-1 findings

1. Guard first line of `serve_doc_html`: FIXED. `DOC_SLUG_PATTERN.fullmatch` is now the first statement, before `load_doc_state` and the template read.
2. Pattern from dict keys: PARTLY FIXED. The pattern is now built from `placeholder_values` keys with `re.escape`, so the names live in one place. BUT the line `placeholder_pattern = re.compile(r"\{\{(" + "|".join(map(re.escape, placeholder_values)) + r")\}\}")` (routes_docs.py:336) is 104 characters. Round 1 asked for lines <=100. See finding A.
3. `DOC_SLUG_PATTERN` in top constants, no duplicated charset: PARTLY FIXED. The charset is now one constant `SLUG_CHARACTERS`, used by `slugify` and `DOC_SLUG_PATTERN`. BUT both are placed at storage.py:~85, in the middle of the file, directly under the comment block that describes `_SAFE_AGENT_ID_RE` ("Mirrors scripts/metrics_common.py ... agent_id ..."). The comment now sits above the wrong constant. See finding B.
4. Generated-slug test removed (it only failed on AttributeError); test overlap removed (test 2 no longer repeats the title assertion, keeps the count comparison). A real legacy-slug test was added. FIXED.
5. Follow-up tasks: `style-404-page-for-unknown-doc-slug` and `hide-legacy-docs-with-invalid-slug-from-doc-list` exist in tasks/todo, yaml front matter valid (`ui_principle`, `adr` path exists, `severity`, `findings: []`), and both are appended to tasks/prioritized.csv. FIXED.

## New findings

A. LOW - routes_docs.py:336 is 104 characters. Wrap it, or build the pattern in a small named helper/constant-free split over two lines.
B. LOW - storage.py: move `SLUG_CHARACTERS` and `DOC_SLUG_PATTERN` to the top constants block (near `_TEMPLATE_VERSION_RE`) so the `_SAFE_AGENT_ID_RE` comment stays attached to `_SAFE_AGENT_ID_RE`.

## Revert check (temp copy, worktree untouched)

Copied HEAD to a temp dir, replaced `src/` with the pre-task `src/` (388648e~1), ran the task test file. All 4 tests fail on their intended assertion:
- `test_title_with_placeholders_is_shown_literally`: `<title>{{SENSITIVE_MODE}}</title>` not in page (title was re-substituted).
- `test_title_placeholder_is_not_substituted_with_config`: config JSON count 4 != 1.
- `test_slug_outside_allowed_set_is_not_served`: 200 != 404.
- `test_legacy_slug_with_uppercase_and_underscore_is_not_served`: 200 != 404.

Temp copy removed.

## Checked and OK
- No behaviour change beyond the slug guard move; ADR 0051 and agents/coop-api.md edits unchanged from round 1 (accurate).
- No new comments, no private imports, module boundaries unchanged.
- Test speed fine.
