---
ui_principle: Honest status
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Show a danger colour and announce the armed hand-over stop button

## Problem
After the first click, the hand-over stop button reads "Stop X now? Click again to confirm" but looks like a normal button, and the label change is not sent to a live region, so a screen reader may not announce it. Found in UI review 2 of hand-over-thread-to-a-fresh-agent (nits 1 and 2).

## Acceptance criteria
- [ ] The armed button has a red border or text with at least 4.5:1 contrast.
- [ ] The armed text is announced in a live region in en and pl.

## Test plan
- UI test checks the armed style and the live region text.

## Implementation
- `_template/doc.html` v115: the armed stop button gets `.hand-over-armed` and `data-armed="true"` (border and text #b91c1c, 6.5:1 on white, bold, also on hover). New sr-only `#hand-over-armed-status` (`role=status`) holds the confirm text (`handover.confirm_stop`, existing en and pl keys) while armed and is emptied when disarmed. No new catalog keys.
- New `tests/ui/test_0056_armed_hand_over_stop_is_danger_and_announced.py` (7 tests: en/pl x 375/768/1440 for style, contrast >= 4.5, live region, focus, no overflow, 44 px target; plus disarm-clears test). Updated `agents/ui-inventory.md`.
- Tests: new UI file 7 passed; test_0056_hand_over_thread_to_a_fresh_agent 17 passed; test_0011_0056_stop_agent_from_the_thread 21 passed; backend 501, scripts 151, scripts/bridges 112 passed; tach check OK.
- Mutation check (each twice): removing the class, the announcement, the border colour, or `data-armed` makes 6-7 tests fail.
- Screenshots: `tasks/review/show-danger-colour-and-announce-armed-hand-over-stop/screenshots/` (normal and armed, en and pl, 375/768/1440).
- Limitations: screen reader output was not tested with a real screen reader; live region is asserted by DOM text and role. Template version renumbered from 109 to 115 at merge.

### Rework round 1
Addresses review-feature-1, review-code-1, review-ui-1 (all low).
- `announceArmedStop` writes the live region only when the text differs, so polls no longer mutate it while armed.
- The armed stop now disarms at once on a click elsewhere, focus moving to another control, or Escape (the language switcher is exempt, so a language switch keeps it armed and re-announces in the new language). `disarmHandOverStop()` is also used by the 5 s timer.
- `renderHandOver` restores keyboard focus to the rebuilt hand-over button that had it (matched by its data attribute and agent), so a timer disarm no longer drops focus to BODY.
- CSS: the colour literal appears once (`color: #b91c1c; border-color: currentColor`).
- Tests (`tests/ui/test_0056_armed_hand_over_stop_is_danger_and_announced.py`, now 24 tests): the bundled test is split into separate tests; dead `WHITE` removed; contrast resolves the first opaque ancestor background (throws if none). New: MutationObserver no-repeat-write test, language switch while armed, second-click clears the region, click elsewhere, Escape (focus kept), Tab away, timer disarm keeps focus.
- Tests run: new UI file 24 passed; test_0056_hand_over_thread_to_a_fresh_agent and test_0011_0056_stop_agent_from_the_thread 17 and 21 passed; backend 501 passed; tach check OK.
- Mutation checks (git archive copy, each twice, all killed): always-write guard removed (no-repeat-write test fails); click, Escape, focusin listeners removed (their tests fail); focus restore removed (Escape focus and timer focus tests fail); language-switcher exemption removed (language test fails). No screenshots added: the armed look is unchanged.

## Review
- Round 1: feature, code and UI reviews CHANGES REQUESTED (all low): live region rewritten on every poll, no disarm on click elsewhere, focus lost on rebuild, test hygiene. All fixed in the rework.
- Round 2: feature review APPROVED, code review APPROVED, UI review APPROVED.
- Merge: template version renumbered to v115 (upgrade was at v114); timer uses `UI_CONFIG.hand_over_confirm_ms` after the merge with upgrade.
- Non-blocking notes filed as follow-up: tidy-armed-stop-second-click-test.
