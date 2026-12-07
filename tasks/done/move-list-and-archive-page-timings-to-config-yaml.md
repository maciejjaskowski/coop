---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# move-list-and-archive-page-timings-to-config-yaml

## Problem
`index.html` and `archive.html` still hold display timings as literals: `setInterval(load, 3000)`, the scroll save delay (200 ms) and the scroll restore delay (600 ms). The `ui:` section of `config.yaml` has the timings of `_template/doc.html` only.

## Evidence
Code review of move-display-timings-to-config-yaml, `tasks/done/move-display-timings-to-config-yaml/reviews/`; the task notes say these were not moved because the task named `doc.html`.

## Acceptance criteria
- [x] The three timings are keys of the `ui:` section of `config.yaml`, each with an env override `INTERACTIVE_DOCS_UI_<KEY>`.
- [x] The hub injects them into `index.html` and `archive.html`.
- [x] The default values do not change.
- [x] No timing literal is left in the two pages.

## Test plan
- Backend test: injected values equal the config values and an env override changes them.
- UI tests of the list and archive pages still pass when run alone.

## Notes
- Follow-up of move-display-timings-to-config-yaml.

## Implementation
- `config.yaml` `ui:` has three new keys: `list_poll_ms: 3000` (poll of `index.html` and `archive.html`), `scroll_save_delay_ms: 200`, `scroll_restore_delay_ms: 600`. Env override `INTERACTIVE_DOCS_UI_<KEY>`. `storage.UiConfig` has the three fields as `DisplayTimingMs` (minimum 1).
- `routes_docs.py`: one helper `_hub_shell_page(file_name)` serves `/`, `/index.html`, `/archive`, `/archive.html`; it injects `{{SENSITIVE_MODE}}`, `{{UI_CONFIG}}` and the catalogs. The pages declare `const UI_CONFIG = {{UI_CONFIG}};`. No timing literal is left in the two pages.
- No template version bump: `_template/doc.html` is unchanged, and `index.html`/`archive.html` have no version marker.
- Docs: `agents/architecture.md`, `agents/coop-api.md`, `agents/ui-inventory.md`.
- Tests (`tests/test_ui_config_display_timings.py`): injected values on all four hub routes, injected env-style override, no numeric timer delay in the two pages, pages use only `UiConfig` fields, and the union of keys used by the three pages equals the `UiConfig` fields (a typo fails). The minimum-bound tests now run for every key.
- Mutants killed (each run twice): literal back in either page, typo key, literal 600, wrong placeholder, config default changed, injection removed. Bound removal on a new field was first a survivor; fixed by parametrising the bound tests over all keys (4 tests kill it).
- Run: backend 604 passed, scripts 151, bridges 112, `tach check` OK. UI files run alone and passed: titles_in_doc_list_and_archive 2, index_page_chrome 3, slug_in_doc_list_frame_src 2, group_and_agent_id_in_doc_list 1, hostile_path_prefix 6, 0054_server_rendered_pages 11, favicon 13.
- Limits: no screenshots (no visible change). The scroll delays have no UI test of their own. The two pages share one poll key (`list_poll_ms`).

## Review
- Rounds: 1 (feature and code; UI not applicable, no template change).
- Findings: none blocking. Non-blocking: `agents/ui-inventory.md` still says "template v110" on the line that now also covers index and archive; the env override test covers only `list_poll_ms`; the scroll delays have no UI test of their own. Filed as a follow-up todo.
- Outcome: APPROVED by feature and code reviewers. Reports in `tasks/done/move-list-and-archive-page-timings-to-config-yaml/reviews/`.
