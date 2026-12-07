# Feature review 1: investigate-covered-controls-in-tab-walk (commit 878f544)

Claim: false positive. `html { scroll-padding-top: var(--sticky-clearance) }` keeps focused controls below `#thread-bar` and `#pinned-note`. No product change (`_template/doc.html` untouched in the commit: confirmed).

## Acceptance criteria
- Reproduce at 375x800 and say if each control is covered: MET (independently re-checked, see review-ui-1.md).
- If false positive, record why: MET. The explanation (the earlier walk counted `toc-select`, the Shared note toggle inside the bars, and `body` after the last stop) is plausible and consistent with my own walk.
- Test plan "assert each focused control is not under the bars": MET by the new test.

## Evidence I produced
- New test file, 2 runs: 6 passed each (53 s, 54 s).
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 328 passed, 1 skipped.
- Mutation (git archive copy, the `scroll-padding-top` rule removed): 3 failed, 3 passed. The 3 Shift+Tab cases fail. The 3 Tab cases still PASS without the rule. The task notes say "3 widths fail" without saying that the Tab direction does not guard anything. The Tab walk is therefore a weak guard; the Shift+Tab walk is the sensitive one.

## Findings
1. The two `before-without-scroll-padding-*` screenshots are byte-identical to the `after-*` ones (same md5: `08b407ba...` and `dd8e1e52...`). They do not show a covered control, so the note "the mutated page, which shows the covered case the guard catches" is wrong. Re-take them with the rule removed (focus a control after Shift+Tab) or delete them and the claim.
2. The "after" screenshots show a different document (General/Artifacts sections) from the test fixture (Pricing/Rollout/...), and the page is at the top, so they do not demonstrate the scrolled state. Take them after a focus that triggers scroll.
3. Say in the task note that Tab cases do not fail without the rule, or add an assertion that makes them sensitive.

Verdict: CHANGES REQUESTED
