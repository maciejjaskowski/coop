# UI review 1: hand-over-thread-to-a-fresh-agent (commit cfbd794, ADR 0056)

Verdict: CHANGES REQUESTED

Method: real Chromium (Playwright, /tmp/claude/pw), throwaway hub on a free port with a temp data dir, fake agent (HTTP calls), clock offset to force timed-out and silent states. en and pl at 1440, 768, 375; states idle, onboarding open, pending, done with proposal, timed out, silent listener, review diff, keyboard focus. 18 runs, 108 screenshots plus `metrics.json` in `screenshots-ui1/` (script: /tmp/claude/pw/ho/run.py). I VIEWED done-en-375, onboarding-pl-375, timedout-en-1440, review-en-768.

## Passes
- Onboarding block opens, command loads, Copy puts the exact command on the clipboard (all 6 runs), button label flips to "Copied"/"Skopiowano".
- Per-listener "Hand over from X", pending, done, timed-out status texts all appear; "Review proposed note" scrolls to the Notatka wspolna proposal with a visible removed/added diff and Save/Cancel; "Skip note and stop" and "Skip hand-over and stop" (silent listener) clear the listener.
- No horizontal overflow in any run (scrollWidth - innerWidth = 0). Zero console errors or page errors.
- Text contrast of all hand-over controls and status text >= 6.29:1 (status 9.9:1, onboarding textarea 14.6:1).
- Keyboard focus: 2px solid indigo-600 outline on the buttons (checked on the stop button).
- At 375: all buttons are 44px high; no clipping in en or pl; wrap is clean.
- Status element has role="status" (implicit polite live region); status changes are announced.

## Findings
1. Touch targets at 768 (medium). At 768 px wide all hand-over buttons are 26px high (Copy 36px); the 44px rule applies only below 768 (`max-md`). The brief requires >=44px at <=768. Make the hand-over buttons reach 44px at 768 too (or state that 768 is tablet and exempt, and change the brief).
2. "Copied" is not announced (medium). The copy feedback only changes the button text for 1.5 s. A screen reader user gets no confirmation, and the label also changes the accessible name of the focused button. Put "Copied" in the existing role=status node (or a second live region).
3. Timed-out wording and options (medium). Timed-out shows "Hand-over from agent-old timed out: no answer." with only "Skip note and stop agent-old". "Skip note" is wrong here: no note was proposed, so the user is told to skip something that does not exist. There is also no "try again" / "Hand over again" action, so a timed-out request (the pi-rpc case in the task notes) can only end in stopping the agent. Use "Stop agent-old" for timed_out (or "Stop without a note") and offer retry.
4. Pending state offers "Skip note and stop" at once (low-medium). While pending the user sees the stop button next to "the agent refreshes the shared note". One misclick on a 12px button discards the hand-over with no confirmation. The label is correct, but consider a visual separation or a confirm step because the action removes the listener.
5. Hand-over purpose is not explained (low-medium). "Hand over from agent-old" and "Start fresh agent" have no hint or title saying what happens (agent is asked to refresh the shared note, then you stop it and start a new one). A first-time user cannot tell the order: copy command first or hand over first. Add one line of help text or titles, and say in the onboarding block that the command is pasted into the new agent.
6. Onboarding command is clipped (low). The textarea shows 3 of ~6 lines at 375 (and the whole text stays selected after Copy, as the screenshot shows). The user cannot see the full command without scrolling the textarea. Raise rows or auto-size it; deselect after copy.
7. Status has no visual state cue (low). Pending, done and timed-out look identical (plain slate-700 text, no icon, no colour), so "timed out" does not stand out from "pending" at first glance. Add an icon or colour (with text kept) per state.
8. Other listeners lose their controls during a hand-over (low, from code reading `handOverActionButtons`). When `state.hand_over` exists only that agent's buttons are shown; with two listeners the second cannot be stopped or handed over until the first is finished. Not triggered in my runs (one listener each); please confirm intent.
9. Polish: the proposal banner in the shared note ("Claude proposed an update to this note ... Show preview") stays English under pl. Pre-existing, outside this commit; noted only because the hand-over flow makes the user land on it.

## Proof of the weak states (viewed)
- done-en-375.png: three controls stack, status "agent-old answered. Review the proposed note.", "Proposal pending - review" pill in the sticky bar.
- timedout-en-1440.png: status text and single stop button (finding 3, 7).
- onboarding-pl-375.png: clipped command (finding 6).
- review-en-768.png: diff visible, Save/Cancel in view.

Implementer screenshots covered only the pending state; the done, timed-out, onboarding and silent states were produced here.
