# Feature review 1: add-priority-field-and-generate-prioritized-csv

Verdict: CHANGES REQUESTED (one misclassification blocks; the rest is low).

Checked at commit 65c0676. Tests: 616 (non-UI), 170 (scripts), 117 (bridges) pass; `tach check` OK; `--check` exits 0.

## Findings
1. (medium, blocks) `fix-failed-save-message-test-for-dismiss-button-text` is P1 but it is test-only. Per "Task priority" test fixes are P2. This also goes against the human preference (features before polish). Reclassify to P2. (The file is gone on `upgrade`; the task is done there, so the merge drops it. Fix anyway if the branch is amended.)
2. (medium) Definition says "P1 = new feature or active blocker for working features". Of 11 P1 files only `add-language-switcher-to-list-archive-and-not-found-pages` is a new feature. Weaker than P1: `fix-polish-inflection-in-changes-from-version-heading` (copy fix), `put-listener-stop-control-in-sticky-thread-bar` ("accepted as optional"), `offset-fixed-tag-popover-from-top-at-375`, `popover-covers-neighbouring-plus-tag-at-768-and-up`, `re-collapse-thread-list-on-resize-across-phone-breakpoint` (layout bugs). Human should confirm, or P1 should include "UI bug on a working feature". Suggest P2 for the optional and copy items.
3. (low) P3 holds `announce-instruction-limit-hint-and-describe-new-variant-button`, `show-danger-colour-and-announce-armed-hand-over-stop`, `hint-that-more-listeners-exist-when-stop-list-is-capped`. These are accessibility and honest-status items; P3 is defined as contrast, touch targets, layout. Edge case, no change required.
4. (low) `show-message-after-failed-listener-stop` P1 (missing error message after a failed action): plausible.
5. (low) `blocked` = 3 files: `apply-owner-request-marker-to-put-agent-instructions`, `harden-owner-only-endpoints`, `cover-api-hand-over-but-not-answer-in-adr-0057`. Not verified that each waits for a human decision; the last name sounds like a plain doc/test task. Confirm.
6. (low) Edge cases by hand: CRLF parses; quoted value (`"P1"`) and trailing comment (`P1 # c`) fail with clear exit 2; BOM file fails with "no yaml preamble"; an unterminated preamble containing priority is accepted. Acceptable.

## Mutation checks (git archive copy in unique temp dir, each run twice)
- Order tuple with blocked first: 3 tests fail both runs.
- `--check` condition forced false: 2 tests fail both runs.
- Unknown priority accepted: 1 test fails both runs.
All mutants killed.

## Merge with `upgrade`
Todo on `upgrade` without priority here: `tidy-test-hygiene-nits`. (`tidy-path-prefix-test-nits` and `harden-hand-over-route-tests-and-docs` were not in `tasks/todo` on `upgrade` at check time; re-run `ls tasks/todo` after merge.) Here but gone on upgrade (remove on merge): add-ui-marker-to-test-0017-sent-comment-rendering, fix-failed-save-message-test-for-dismiss-button-text, name-the-chrome-title-literal-in-index-page-chrome-test, rename-page-background-channel-in-sent-comment-test, tighten-ui-review-env-script-literal-path-test-and-sed-escape.
The merge agent must add `priority:` to each new upgrade todo file (test nits: P2), then run `python scripts/gen_prioritized_csv.py` and `--check`. `test_every_repository_todo_file_has_an_allowed_priority` fails until then.
UI review: N/A.
