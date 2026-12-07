# Code review 2: move-display-timings-to-config-yaml (head db05688)

Verdict: APPROVED

Runs: backend 511 passed; scripts 151 passed; bridges 112 passed; `tach check` OK.

Round 1 findings:
1. Key-consistency test: DONE. `test_template_uses_exactly_the_ui_config_fields` asserts the set of `UI_CONFIG.<name>` in `_template/doc.html` equals `UiConfig.model_fields`.
2. Lower bound: DONE. `DisplayTimingMs = Annotated[int, Field(ge=MIN_DISPLAY_TIMING_MS)]` with named constant (1); yaml and env tests for 0 and -5 (parametrized). No new comments, no magic numbers (test values use named constants).

Mutations (git archive db05688 in a unique temp dir, each run twice, same result both times):
- `UI_CONFIG.poll_ms` to `UI_CONFIG.pol_ms`: killed (1 failed).
- remove the `ge` bound: killed (4 failed).
- drop `UI_CONFIG` injection: killed (4 failed).
- `MIN_DISPLAY_TIMING_MS = 0`: killed (2 failed).

Findings:
1. Minor: `agents/ui-inventory.md` line 206 says "template v108"; the template version is v109 (see the `_template/doc.html` history block). The merge agent must fix the number when it renumbers.
