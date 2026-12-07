# Code review 1: move-list-and-archive-page-timings-to-config-yaml (87060fb)

Verdict: APPROVED

1. No magic constants left in index.html / archive.html; keys live in config.yaml and `storage.UiConfig` (DisplayTimingMs); env override documented.
2. Three duplicated route bodies collapsed into `_hub_shell_page`. No new code comments.
3. Docs in sync: architecture.md (`ui` section), coop-api.md, ui-inventory.md match the code. Nit: ui-inventory.md still says "template v110" on the line that now also covers index/archive (no version marker there); harmless.
4. No private cross-module imports; `tach check` passes.
5. Test naming: `tests/test_ui_config_display_timings.py` has no ADR number, but the task is `adr: none` and the file predates it; no change needed.
6. Nit: env override test covers only `list_poll_ms`; the other two keys share the mechanism, so acceptable.
