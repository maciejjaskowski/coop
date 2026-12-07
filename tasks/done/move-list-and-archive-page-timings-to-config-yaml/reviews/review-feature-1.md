# Feature review 1: move-list-and-archive-page-timings-to-config-yaml (87060fb)

Verdict: APPROVED

1. All three literals moved (poll 3000 in index and archive, scroll save 200, scroll restore 600). grep of both pages: no numeric timer delay left; only `UI_CONFIG.*` delays.
2. Defaults unchanged (3000 / 200 / 600 in config.yaml, asserted by DEFAULT_UI_TIMINGS test).
3. Env override `INTERACTIVE_DOCS_UI_LIST_POLL_MS` tested through `load_section`; same mechanism as merged `move-display-timings-to-config-yaml`. Min bound (1) now tested for every key.
4. Routes `/`, `/index.html`, `/archive`, `/archive.html` all inject via `_hub_shell_page`; 4 routes tested (placeholder gone, JSON equals `storage.UI`).
5. Run: backend 604 passed, scripts 151, bridges 112, `tach check` OK, UI test_0054 11 passed (1 Playwright run). Mutants (each x2) killed: literal back in archive.html (1 fail), index route bypassing helper (4 fail), config default changed (1 fail).
6. Minor, no action: scroll delays have no UI test of their own (stated limit); both list pages share one key `list_poll_ms` (documented).
