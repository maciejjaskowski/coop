---
ui_principle: none
adr: []
findings: []
severity: low
---

# Move the JS display timings to config.yaml

## Problem
All display timing constants of `_template/doc.html` are JS constants: `RESOLVE_SAVE_ERROR_VISIBLE_MS`, `POLL_MS`, `NOTES_POLL_MS`, `METRICS_POLL_MS`, `TASKS_POLL_MS`, `TOC_CLOCK_MS`, `SEARCH_DEBOUNCE_MS`, `SEARCH_HIGHLIGHT_MS` and similar. Only `outbox.*` and `drafts.*` timings are in `config.yaml`. The rule is "config.yaml with env override".

## Evidence
Code review 1 of dismiss-failed-save-toast-for-resolve-toggle, `tasks/done/dismiss-failed-save-toast-for-resolve-toggle/reviews/review-code-1.md`, point 1.

## Acceptance criteria
- [ ] All display timing constants are in a `ui:` block of `config.yaml`, each with an env override.
- [ ] The hub injects them into the template like `{{OUTBOX_CONFIG}}` and `{{DRAFTS_CONFIG}}`.
- [ ] The default values do not change.
- [ ] The template version and the changelog are bumped.

## Test plan
- Backend test: the injected values equal the config values and an env override changes them.
- UI tests that read a timing constant still pass when run alone.

## Notes
- Non-blocking follow-up from the batch 19 reviews.

## Implementation
- `config.yaml` has a new `ui:` section with ten keys: `poll_ms`, `notes_poll_ms`, `metrics_poll_ms`, `tasks_poll_ms`, `toc_clock_ms`, `search_debounce_ms`, `search_highlight_ms`, `resolve_save_error_visible_ms`, `hand_over_copied_ms`, `hand_over_confirm_ms`. Defaults equal the old JS constants. Env override: `INTERACTIVE_DOCS_UI_<KEY>`.
- `storage.UiConfig` and `storage.UI`; `routes_docs.py` injects `{{UI_CONFIG}}`; the template reads `UI_CONFIG.<key>`. The ten JS constants are gone.
- Template version 110 with a history entry. Docs updated: `agents/architecture.md`, `agents/coop-api.md`, `agents/ui-inventory.md`, `CONTEXT.md`.
- Tests: `tests/test_ui_config_display_timings.py` (injected values, defaults, env override, no `*_MS` constants left); placeholder lists in three existing tests extended. Mutation-checked on a copy.
- Run: backend 505 passed, scripts 138, bridges 102. UI files run alone: failed_save_toast_dismiss 21, hand_over 17, history_search 9, persist_drafts 16, agent_liveness 3, offline_outbox 2 passed; `test_0053_resolve_section_action.py` 19 passed, 1 failed.
- Known: the 1 failure (`test_failed_save_shows_a_status_message_naming_the_section_adr_0053`, the message text includes the dismiss "x") fails the same way on `upgrade` without this change.
- Not moved: `outbox.*`, `drafts.*` (already in config) and the `index.html`/`archive.html` poll constants (task names `doc.html`).

### Rework round 1
- Merged `upgrade`; the template is now v110 (upgrade has v109 from another task). History entry renumbered.
- New test: every `UI_CONFIG.<name>` in the template is a `UiConfig` field and every field is used. Mutants (`poll_ms` to `notes_poll_ms`, typo `pol_ms`) are killed, each run twice.
- `UiConfig` fields are `DisplayTimingMs` (`Field(ge=MIN_DISPLAY_TIMING_MS)`, minimum 1). Tests reject 0 and -5 from yaml and from env. Removing the bound is killed (4 tests), twice.
- Run: backend 511 passed, scripts 151, bridges 112, `tach check` OK.

## Review
- Round 1: feature APPROVED, UI APPROVED, code CHANGES REQUESTED (one small test gap: `UI_CONFIG.<name>` usage in the template was not checked against `UiConfig` fields). Fixed in rework 1 (new test, minimum-bound `DisplayTimingMs`, mutants killed).
- Round 2: feature, code and UI APPROVED.
- Outcome: merged into `upgrade`; template version 110. Reports: `tasks/done/move-display-timings-to-config-yaml/reviews/`.
