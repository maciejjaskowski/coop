# UI review 1: move-display-timings-to-config-yaml

Verdict: APPROVED

Behaviour is unchanged with default config. Screenshots: `screenshots-ui1/doc-1440.png`, `screenshots-ui1/doc-375.png` (default config; page renders, sections visible).

Tests run alone: test_0053_failed_save_toast_dismiss 21 passed; test_0017_persist_drafts 16 passed; test_0050_history_search 9 passed. (One loop run of persist_drafts was refused by the 3-run limit; re-run alone: passed.)

Pre-existing failure confirmed on a `git archive upgrade` copy: `test_0053_resolve_section_action.py::test_failed_save_shows_a_status_message_naming_the_section_adr_0053` fails there too (1 failed, 19 passed), same as on the task branch. Not caused by this task.

Config used end to end at 1440 and 375:
- `INTERACTIVE_DOCS_UI_POLL_MS=700`: `UI_CONFIG.poll_ms` is 700 in the page; 8 `/api/state` polls in 5.5 s (default: 3).
- `INTERACTIVE_DOCS_UI_SEARCH_DEBOUNCE_MS=1200`: history search request fires 1.21 s after typing (default 0.21 s).

Findings (non-blocking):
1. Follow-up task recommended: fix `test_failed_save_shows_a_status_message_naming_the_section_adr_0053` on `upgrade` (message text includes the dismiss "x"; assertion should compare the text node only).
