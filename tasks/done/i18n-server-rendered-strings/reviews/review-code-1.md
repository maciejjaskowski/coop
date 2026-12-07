# Code review 1: i18n-server-rendered-strings (b935c11)

Verdict: CHANGES REQUESTED

## Checked (no finding)
- Comments: none in `messages.py` logic, `page-messages.js`, the three pages, `routes_docs.py` changes. (`messages.py` has a module docstring; see nit 2.)
- Magic constants: named in `messages.py` (`BASE_LANGUAGE`, `CATALOG_DIR_NAME`, ...) and `page-messages.js`. No new config needed (catalog dir is fixed by the template layout).
- Docs in sync: `agents/coop-api.md` (`language` field), `agents/ui-inventory.md`, `agents/architecture.md` (item 54), `CONTEXT.md` (Message catalog), `tach.toml` (`messages` module, `routes_docs` depends on it). `tach check` passes.
- Private cross-module use: `messages.py` uses only public `storage.TEMPLATE_DIR`; `scripts/check_no_cross_module_private_use.py` clean per implementer, and I found no `_x` imports in the diff.
- Test names: `tests/test_0054_server_rendered_catalog.py` and `tests/ui/test_0054_server_rendered_pages.py` match ADR 0054.
- `language` validation: the field is `str | None` in `CreateDocRequest` (non-strings give 400). The value only goes through `messages.translate`, which whitelists against the loaded catalogs (`supported_language`), so an unknown or hostile value gives English; it is never written to disk or into HTML. Direct call with `de` returned English; `123` returned 400.
- `test_style_404_page_for_unknown_doc_slug`: the new assertion `"<script>x" not in response.text` still proves the hostile slug (`%3Cscript%3Ex`, decoded `<script>x`) is not reflected. The old `"<script>" not in text` cannot work any more (the page has its own script tag). The assertion would fail if the slug were reflected unescaped. It does not cover an escaped reflection (`&lt;script&gt;x`); that was not covered before either (nit 4).

## Mutation checks (`git archive` copy in `$TMPDIR`)
- Drop the language whitelist (`return primary or None`): `test_unsupported_language_falls_back_to_english` fails. Caught. (No test goes through `POST /api/docs` with an unsupported language; the unit test is enough.)
- Drop the `</` escaping of the inlined catalog (`catalogs_json` unescaped): 20 passed. SURVIVES. See must 1.

## Must
1. No test for the escaping of the inlined catalog. `render_catalogs_into` replaces `</` with `<\/`, and that line has no failing test when removed. Add a test in `tests/test_0054_server_rendered_catalog.py` that makes `messages.load_catalogs` return a value containing `</script><img src=x onerror=alert(1)>` (monkeypatch), renders a page, and asserts that the page has exactly one closing `</script>` per script tag of the template (or that `</script>` from the value is absent) and that the embedded JSON parses back (after `<\/` is read by JSON.parse it equals the original value). Run in a real browser is optional.

## Should
1. Escaping is too narrow. `<!--<script>` inside a catalog value is left as-is by `render_catalogs_into` (checked: output `{"k": "<!--<script>"}`). In the HTML script data state, `<!--` followed by `<script` enters the "double escaped" state, so the page's real `</script>` no longer closes the block and the page breaks. Catalog files are repository-owned, so this is not exploitable today, but the function claims to embed safely. Escape every `<` as `<` (valid JSON and JS) instead of only `</`; this covers `</script`, `<!--` and `<script`. Add the test of must 1 for `<!--<script>` too.
2. `messages.load_catalogs()` reads and parses both JSON files from disk on every call; `translate` calls it twice (once through `supported_language`) and every page render calls it again. Reading live is the repo's pattern for templates, so this is acceptable for pages, but `translate` should load once per call. Pass the loaded catalogs along (`supported_language(tag, catalogs)`) or cache with a clear reload rule.
3. `SENSITIVE_MODE` is replaced before the catalogs are inlined, so a catalog value that contains `{{SENSITIVE_MODE}}` stays literal. Fine today; the order matters, so a test that fixes it would help (optional).

## Nit
1. `index.html` `createDoc` builds the body in two branches that differ only by `group`; build `{ title, language }` once and add `group` when set.
2. `messages.py` module docstring explains behaviour; the policy says no comments. Rename or drop if the repo rule is strict (other modules also have docstrings, so this is low priority).
3. `index.no_group` text is used both as the group label and as the sentinel for "no group" in the add-thread click handler. A real group named like the label (for example "Bez grupy") would be treated as no group. Pre-existing logic with a literal; the catalog makes the value language dependent. Prefer a data attribute that marks the ungrouped section.
4. Add an assertion in the 404 test that the escaped form of the slug is absent as well.
