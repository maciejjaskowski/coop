# UI review 2: hand-over-thread-to-a-fresh-agent (commit dd3d3c6, ADR 0056)

Verdict: APPROVED

Method: real Chromium (Playwright), throwaway hub (temp data dir, free port), clock offset for timed-out. en and pl at 1440, 768, 375; states idle, onboarding+copy, pending, armed (first stop click), done+review, timed out, retry pending, two listeners. Script: `screenshots-ui2/run.py` (full matrix, 0 console or page errors) plus a short copy-only re-run (results `copy-en.json`, `copy-pl.json`; the first matrix read the copy state too early, a test race). I VIEWED copied-en-375, armed-pl-375, timedout-en-768, review-pl-375.

## Round 1 findings, verified
1. 44px targets: FIXED. All hand-over buttons and Copy are 44px at 768 and 375 (en and pl, every state). At 1440 they are 26px (Copy 36), above the 24px compact minimum. No horizontal overflow anywhere.
2. Copied live region: FIXED. `#copy-status` (role=status) shows "Copied" / "Skopiowano" 300ms after click and empties after ~1.5s. The button label no longer changes. Clipboard equals the command in en and pl.
3. Timed out: FIXED. Buttons "Hand over again from agent-old" and "Stop agent-old" (pl equivalents). Retry returns to pending in all 6 runs.
4. Two-click stop: FIXED. First click gives "Stop agent-old now? Click again to confirm"; listener still present; focus stays; label reverts after 5s; second click clears the listener.
5. Help text: FIXED. `#hand-over-help` under the controls and "Paste this command into the new agent." in the onboarding box, en and pl.
6. Full command and selection: FIXED. Textarea height equals scrollHeight (72 / 88 / 152px at 1440 / 768 / 375), no clipping. After Copy the selection length is 0 and focus is on the Copy button (re-run at 375, en and pl).
7. Distinct states: FIXED. Pending (hourglass, sky tint and border), done (check, emerald), timed out (warning sign, amber); text kept, not colour only.
8. Two listeners: FIXED. While A is pending, B shows "Stop agent-two" and stopping B clears only B; A needs two clicks. With nothing pending both show "Hand over from X".
9. pl proposal banner: FIXED. Banner is Polish; diff and Zapisz/Anuluj visible at 375.

## New findings
1. (nit) The armed "Stop X now? Click again to confirm" button looks like a normal button (no danger colour). The text carries the meaning; a red border would help.
2. (nit) The armed label change is not sent to a live region; the focused button's name change may or may not be announced. Acceptable.
3. (nit, pre-existing) Relative times show "0h00" in the proposal banner and "Last saved 0h00".
4. (nit) Selection clearing after Copy was re-verified only at 375, same code path at other widths.

No must or should items.

Evidence: `screenshots-ui2/` (PNG per state, width, language).
