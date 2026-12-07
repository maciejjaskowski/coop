# Feature review 1 - show-danger-colour-and-announce-armed-hand-over-stop (2bb6992)

Verdict: CHANGES REQUESTED (one low-severity gap; criteria are met)

Verified: new UI file 7 passed (run via scripts/ui_review_env.sh); backend 501 passed; tach check OK.
Mutants (each run twice, in a git-archive copy): remove class add -> 6 fail; announcement forced "" -> 6 fail; border colour changed -> 6 fail; own mutant "announce not cleared when disarmed" -> 1 fail (the disarm test). All killed.

Acceptance criteria
- Red border and text, >= 4.5:1: met. #b91c1c (Tailwind red-700, same as the offline banner and send-failed text) on the button's bg-white = 6.5:1. The button is only rendered in #hand-over-actions on the white toolbar, so there is one background. Hover is overridden (.hand-over-armed:hover beats hover:text-indigo-600). Focus ring stays indigo and stays visible.
- Announced in live region en and pl: met. #hand-over-armed-status is role=status, sr-only, in the static page shell, so it exists wherever the button can render. Uses existing handover.confirm_stop (en+pl). Language switch calls render(lastState), so text is re-translated; no stale text.
- Cleared on disarm: met for timeout (tested), for the second click (stopHandOverAgent nulls the arm, cleared at the next render), and when hand status leaves pending.

Findings
1. (low) Possible repeated announcement. announceArmedStop sets textContent on every render(), and render() runs on every 2.5 s poll. Assigning textContent replaces the text node even when the text is identical, which is a DOM mutation; some screen readers re-announce on that. During the 5 s armed window this can repeat the message about twice. Fix: write only when the text differs. Add a test that counts mutations of the region (MutationObserver) across more than one poll while armed. No existing test covers this.
2. (low, test gap) Not tested: switching language while armed (region and button text change together), and the second-click stop path emptying the region. Disarm-by-timeout is the only clearing path tested.
3. (info) Screen reader behaviour was not tested with a real screen reader (stated by the implementer). Acceptable; finding 1 is the realistic risk.
4. (info) Armed state is conveyed by colour plus label text plus bold, so it does not rely on colour alone. Good.
