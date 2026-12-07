# Feature review 2 - post-pi-thinking-before-reply (d4c9bd3 on 3088bfd)

Verdict: APPROVED

## Checks done
- Sandbox off: `scripts/bridges` 96 passed; `scripts` 116 passed; `--ignore=tests/ui` 445 passed. (A first run inside the sandbox gave 1 + 7 unrelated failures; they pass with sandbox off.)
- Mutation checks on `git archive d4c9bd3` copies in `$TMPDIR/mut2` (real worktree untouched, `git status` clean):
  - try/except removed from `_hand_over_thinking`: `test_adr_0047_a_failing_thinking_post_does_not_cut_the_turn_short` FAILS (RuntimeError). Good.
  - final and thinking `hub.reply` calls swapped in `daemon.py`: `test_adr_0047_thinking_the_bridge_did_not_hand_over_is_posted_before_the_final_reply` FAILS, as does the older order test. It asserts the real list of `(kind, text)` in hub order, not just counts. Good.

## Round 1 findings
- F1 (hub error mid-turn): FIXED. Error is caught and logged, turn continues; the new test sends two turns, so a leftover event stream would show up in turn 2.
- F2 (end-to-end order for no-hand-over): FIXED by the new daemon test.
- F3 (fallback not in ADR): FIXED. ADR 0047 amendment has the sentence, plus the failing-hub-call sentence.
- F4 (info, ADR status): unchanged, correct; human must accept the amendment.

## Findings
1. (info) Why the backend count stayed 445: `pytest.ini` has `testpaths = tests`. The 2 new tests live in `scripts/bridges/`, which that run does not collect. They are counted only by the `scripts` runs (114 -> 116, bridges 94 -> 96).
2. (info) The failing-post test asserts only that the turn finishes and `posted_own_reply` is True; it does not assert the error log line. Acceptable.
