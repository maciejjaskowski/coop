# Feature review 2: add-priority-field-and-generate-prioritized-csv

Verdict: APPROVED (low notes only).

Checked at commit 2bd4787. Tests: 616 (non-UI), 172 (scripts), 117 (bridges) pass; `tach check` OK; `gen_prioritized_csv.py --check` exits 0. CSV set == todo set (65 names, no duplicates). UI review: N/A.

## Round-1 findings
1. Test-only task as P1: fixed. The file is gone (done on `upgrade`); no test-only task is P1.
2. Weak P1 definition: fixed. Human definition is now in `agents/dev-practices.md`.
3. P3 holds accessibility items: fixed. The four items are now P2.
4. `show-message-after-failed-listener-stop` P1: fits "user-met defect".
5. `blocked`: only `apply-owner-request-marker-to-put-agent-instructions` and `harden-owner-only-endpoints`; both say they wait on the human accepting ADR 0057 (Proposed). `cover-api-hand-over-but-not-answer-in-adr-0057` is now P2 (it edits ADR text only). Correct.
6. Merge with `upgrade`: done; `tidy-test-hygiene-nits`, `tidy-path-prefix-test-nits`, `harden-hand-over-route-tests-and-docs` have `priority: P2`.

## Classification sanity check (Problem text read for all P1, blocked, and borderline files)
P1 (10): add-language-switcher (feature); avoid-stopped-listener-reappearing, show-message-after-failed-listener-stop, show-error-when-a-shared-script-fails-to-load, show-relative-time-in-proposal-banner (wrong behaviour/text); fix-polish-inflection (wrong text); popover-covers-neighbouring-plus-tag (click hits wrong target); offset-fixed-tag-popover-from-top-at-375 and re-collapse-thread-list-on-resize (UI bugs); put-listener-stop-control-in-sticky-thread-bar (an enhancement, "accepted as optional").
P2 and P3 spot checks fit the definition.

## Notes (low, do not block)
1. `put-listener-stop-control-in-sticky-thread-bar` is closer to an optional improvement; P1 is defensible, the human may lower it.
2. `offset-fixed-tag-popover-from-top-at-375` says "not blocking" and is layout; it could be P3. The human definition ("UI bug") allows P1.
3. `announce-instruction-limit-hint...` and `show-danger-colour...` are accessibility gaps, not blockers to use: P2 matches the definition.

## Mutation checks (git archive copy, unique dir, each twice)
- Header skipped by position (`[1:]`): 1 test fails both runs.
- Blocked sorted first: 3 tests fail both runs.
Both killed.
