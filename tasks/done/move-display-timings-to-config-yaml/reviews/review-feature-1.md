# Feature review 1: move-display-timings-to-config-yaml

Verdict: APPROVED

Checked against the task acceptance criteria:
- `ui:` block in `config.yaml` with 10 keys; env override `INTERACTIVE_DOCS_UI_<KEY>` via `load_section` (unit-tested).
- Hub injects `{{UI_CONFIG}}` like `{{OUTBOX_CONFIG}}` (`routes_docs.py`).
- Defaults: all 10 verified against the old constants in `upgrade:_template/doc.html`: POLL 2500, NOTES_POLL 15000, METRICS_POLL 5*60*1000=300000, TASKS_POLL 5000, TOC_CLOCK 30000, SEARCH_DEBOUNCE 200, SEARCH_HIGHLIGHT 3000, RESOLVE_SAVE_ERROR_VISIBLE 8000, HAND_OVER_COPIED 1500, HAND_OVER_CONFIRM 5000. All equal.
- Template v108 and history entry present.
- End to end (Chrome, 1440 and 375): `ui.poll_ms=700` gave 8 state polls in 5.5 s (default: 3); `ui.search_debounce_ms=1200` delayed the history search request by 1.2 s (default 0.2 s).

Findings (non-blocking):
1. `index.html` and `archive.html` keep literals (`setInterval(load, 3000)`, scroll save 200 ms, restore 600 ms). The task names `doc.html`; acceptable. Recommend a follow-up task to move them to `ui:` too.
2. v108 is also claimed by other in-flight tasks; the merge agent renumbers.
