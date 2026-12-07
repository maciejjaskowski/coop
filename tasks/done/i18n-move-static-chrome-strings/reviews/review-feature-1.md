# Feature review 1: i18n-move-static-chrome-strings (commit 45be5cf)

## Acceptance criteria
1. Every static string in `_template/doc.html` uses `t(key)`: MET for static markup. A script scan of the body markup found no literal `title`, `aria-label`, `placeholder` or `alt` attribute and no literal text node. Exception: initial text `connecting…` in the status element (a status label; belongs to `i18n-move-dynamic-strings`). Script-built markup uses `tHtml` or `data-i18n-*`.
2. Every key in en first, then pl: MET. Key sets are equal (see mutation checks).
3. `agents/ui-inventory.md` lists key groups and binding attributes: MET.

## Test plan
- Polish at 375/768/1440 px: `test_polish_chrome_text_and_tooltips_fit_every_width` (3 viewports, also checks no horizontal overflow). Screenshots en/pl at 375/768/1440 are in the task folder.
- Key sets equal: `tests/test_0054_catalog_keys.py` and a UI twin.

## Behaviour checks
- pl and en both render: PASS.
- Switch without reload: PASS (window marker survives pl -> en).
- Draft survives: PASS (half-typed new-section title kept, form still open after switch). `applyStaticChrome` only sets text and attributes of marked nodes.
- `prompt()` text uses `t()`: PASS (column prompt tested in both languages).

## Runs
- Backend: 373 passed. (7 `test_token_usage` tests fail with EPERM inside the sandbox only; they pass unsandboxed.)
- UI: static_chrome 11 passed, language_switcher 14 passed, message_catalog 10 passed.
- Mutations on `git archive` copies: delete pl `common.fold` -> equal-key-sets test fails; delete `common.send` from en and pl -> used-key test fails; misspell the `data-i18n-text` key of `#collapse-all` -> 2 backend tests fail and 6 UI tests fail.

## Non-blocking notes
- `metrics.cache_title` keeps the old language until the next poll: acceptable (transient tooltip, metrics poll often, limit is documented in ui-inventory).
- Still literal English: `Changes from <b>Version N</b> to <b>Current</b>` (template lines ~2079, ~2220), `Search failed.`, `zapisywanie…`, pending-comment labels, `disconnected — retrying…`, `connecting…`. These are dynamic or status strings. `tasks/todo/i18n-move-dynamic-strings.md` does not name "Changes from ... to ..."; make sure it is covered.
- Version 84 vs 83 on upgrade: merge agent renumbers.

APPROVED

1. (Non-blocking) Cover the "Changes from X to Y" heading in `i18n-move-dynamic-strings`.
2. (Non-blocking) Renumber the template version at merge.
