# Feature review, round 1: show-failed-save-message-for-resolve-toggle

Commit ef8a92b. Task file, ADR 0053 and the earlier review of `resolve-section-action` read.

## Checked
- Backend suite: 349 passed, 1 skipped. UI file `test_0053_resolve_section_action.py`: 14 passed.
- 500 response: section reverts, message "Alpha was not saved. The section is as before." names the section, role=status. Covered by test and by the screenshots (after-375, after-1440).
- Network error (route abort): reverts, message shown, title stays text (hostile title test).
- Message is cleared at the start of the next click (`setResolveSaveError("")`). A successful save leaves it empty (test 3).
- Focus after revert: `showSectionResolved()` calls `.focus()` on `button.resolve-toggle` for both the optimistic change and the revert. Probe at 375/768/1440 confirmed `document.activeElement` is the section's Resolve button after the failure. This meets the requirement of the earlier review.
- Poll re-render: the message lives outside `#columns`, so a re-render does not remove it. Probe: text unchanged 6 s after a new section arrived through the poll.

## Mutation check (git archive copy in $TMPDIR/mut-sfm)
Removed the line `setResolveSaveError(resolveSaveFailedMessage(sectionId));`.
Result: 2 failed (status message test, escape test), 12 passed.
The task text says "the 3 new tests must fail". The third test (success shows no message) is a negative test and cannot fail with this mutation. It would fail only with a mutation that shows the message always. Not a defect. Accepted.

## Findings
1. (important, shared with the UI review) The message is a plain block above `#columns`. When the section is far down the page it is outside the viewport. Probe with 12 sections, click Resolve on section 10 with a failing PUT: message top was -2681 px (375), -2243 px (768), -2075 px (1440) relative to the viewport. The user sees only the button flip back, which is the exact lost-communication problem the task wants to fix. Acceptance criterion 1 ("the page shows a short message") is met only for sections near the top. Fix: show the message where the user looks (next to the section's button or in the section summary), or make it a fixed or sticky status bar below the thread bar, or scroll it into view.
2. (minor) Missing tests: focus returns to the Resolve button after a failed save; message while a poll re-render happens. Add at least the focus one.
3. (minor) Limitation "no timeout" is accepted, but a second failure on another section replaces the first message silently. Accept, note only.

Verdict: CHANGES REQUESTED
