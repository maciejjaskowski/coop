# Code review 1: i18n-move-static-chrome-strings (commit 45be5cf)

## Checklist (agents/REVIEW_CODE.md)
- Comments: no new code comments. The only comment change extends the template version-history block (allowed).
- Magic constants: none new. `STATIC_CHROME_BINDINGS`, catalog keys and test constants are named.
- `agents/coop-api.md`: no API change, in sync. `agents/architecture.md` flags: unchanged, in sync.
- `agents/ui-inventory.md`: updated (key groups, attributes, `tHtml`, sparkline limit; the stale "hardcoded Polish" paragraph is rewritten).
- Test names: `tests/test_0054_catalog_keys.py`, `tests/ui/test_0054_static_chrome_strings.py` match ADR 0054.

## XSS (ADR 0051)
- `tHtml(key)` is `escapeHtml(t(key))`. Every call in the diff passes a key only (or picks a key by ternary); no user data goes in. It is used in text nodes and in double-quoted attributes; `escapeHtml` escapes quotes, so no attribute breakout.
- `applyStaticChrome` uses `textContent` and `setAttribute`, never `innerHTML`; catalog text cannot become markup.
- `buildColumnSkeleton` and the other `innerHTML` uses carry no unescaped catalog text. Markdown and diff paths are unchanged.

## Test strength (tests/test_0054_catalog_keys.py)
- Three checks: equal key sets, every used key in en, every en key used. Each mutation tried (delete pl key; delete a used key; misspell a `data-i18n-text` key) fails the matching test. Strong enough.
- Weakness (non-blocking): used keys are found by regex (`t(` or `tHtml(` plus up to 160 chars, and `data-i18n-*`). A key built by concatenation is invisible; the test exempts `column.width_` and all `language.` keys by prefix. Literal-text guard belongs to `i18n-guard-tests`.

APPROVED

1. (Non-blocking) Narrow the `language.` prefix exemption in `test_every_catalog_key_is_used` to exact keys.
2. (Non-blocking) Template version 84 needs renumbering at merge.
