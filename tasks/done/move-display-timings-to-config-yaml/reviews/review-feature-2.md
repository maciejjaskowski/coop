# Feature regression review 2: move-display-timings-to-config-yaml

Verdict: APPROVED

Evidence: full backend, scripts, bridges suites and `tach check` green (511 / 151 / 112). Defaults in `config.yaml` equal the former JS constants (test `test_ui_config_defaults_equal_the_former_js_constants`). Merge of upgrade intact: history block in `_template/doc.html` keeps v108 (collapse-leading-slashes) and v109 (this task); no stray history lines changed. Env override and the new `>= 1` validation work (0 and negative rejected via yaml and env), so a hot-loop poll cannot be configured.

Findings:
1. Minor: `agents/ui-inventory.md` line 206 says v108, should be v109 (also the numbering clash with `replace-document-write`, which the merge agent renumbers; update docs then).
