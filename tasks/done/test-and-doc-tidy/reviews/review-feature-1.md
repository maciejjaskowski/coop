# Feature review 1: test-and-doc-tidy

Verdict: APPROVED

Scope: each task's Problem text against `git diff upgrade...HEAD`. UI review N/A: no product code or rendered markup changed. The only `_template/doc.html` change is the header comment (changelog entries and the v102 rewrap). `tests/test_template_version_tagging.py` passes (5 passed).

Runs: `pytest -q -p no:tach --ignore=tests/ui` 634 passed. `scripts` 170 passed, 2 failed (the 2 known CSV tests). `scripts/bridges` 117 passed. `tach check` OK.
Mutations (git archive copy, each twice): changelog v50 entry removed -> new changelog test fails (killed). CONTEXT.md line unwrapped -> wrap test fails (killed). `PW_PYTHON_PATTERN` unescaped -> 2 pattern tests fail (killed).

## Per task
1. tidy-path-prefix-test-nits: all six criteria met. expect_response wrappers check status < 400, constants moved to top, route/HTML/CDN names added, URL helper and fixture extracted. `max_prefix_length`: the architecture.md wording ("enforces only a lower bound of 1 on purpose ... operator setting ... a large value only widens which header values the hub accepts") is accurate for `PublicUrlConfig` (ge=1 only). OK.
2. tidy-test-hygiene-nits: count asserted exactly (limit 2 starts, limit 1 refuses; 1 real + 3 lookalike runs). REFUSAL_TEXT removed. Alias removed. `> span` dependency removed. Title asserted via thread-link count. GNU sed check not done (known, accepted).
3. rename-send-logs-durations-test: renamed to 0044. 0044 is the pi-rpc bridge ADR, the right home for `PiRpcBridge`. ADR 0044 does not mention timing logs, but no ADR does; the task allowed 0044. See finding 1.
4. move-loaded-machine-wait-constant: done, blank lines gone.
5. add-missing-template-changelog-entries: v47-v53 present, plus v54 (ADR 0051). Accuracy: every symbol named (formatCommentTime, autoGrowCommentBox, sectionAndTabs, historyState, diffOps, toc-toggle, offline-banner, thread-search, data-entry-id, SANITIZE_CONFIG, data-autogrow) exists in the template. ADR numbers match the task commits (0017 outbox, 0045 toc, 0049 liveness, 0050 history, 0051 sanitize). Ascending order matches the file (v12 to v117); the task text said descending, the implementer's deviation is correct and documented. Duplicate v54: git history shows sanitize-rendered-markdown and sticky-thread-header both landed as 54, so two v54 entries is the true record. The new test (range 42 to current, header only) is sensible and kills the missing-entry mutant.
6. wrap-long-lines: all four passages wrapped, wording unchanged (pure rewrap). One test case per passage.

## Findings (all low, none blocking)
1. ADR 0044 does not describe timing logs; the rename is the best available number. The "ADR coverage hook passes" claim is weak: `scripts/check_adr_test_coverage.py` scans only `tests/`, so it never sees `scripts/bridges/test_pi_rpc.py`.
2. The changelog test accepts any header line starting `vNN`, so a wrapped prose line that starts with `vNN ` could mask a missing entry.
3. v40 and v41 still have no entry (documented as follow-up).
