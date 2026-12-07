# Code review, round 1: cover-api-hand-over-but-not-answer-in-adr-0057

Verdict: CHANGES REQUESTED

Checked: `tests/test_cover_api_hand_over_adr_0057.py`. No code comments. No magic constants beyond the doc paths and asserted phrases (the test subject). The file name carries ADR number 0057. `agents/coop-api.md` and `agents/architecture.md` need no change (no code change).

Mutation check (minimal copy in a temp dir under $TMPDIR; each mutant run twice; temp dir deleted; real worktree untouched):
- A. Remove `POST /api/hand-over` from Context: `test_adr_lists_hand_over_request_as_owner_only` fails (2/2).
- B. Remove the "/answer is not owner-only" sentence: `test_adr_excludes_hand_over_answer` fails (2/2).
- C. Status to Accepted: `test_adr_stays_proposed` fails (2/2).
- D. Remove exclusion phrase from the harden task: `test_harden_task_matches_adr` fails (2/2).
- E. Remove the hand-over mention from the harden task: `test_harden_task_matches_adr` fails (2/2).
- F. Add a Decision line saying `/answer` needs the marker, keep the exclusion sentence: all 4 tests PASS (2/2). Mutant survives.

Findings:
1. Weak test (mutant F). `test_adr_excludes_hand_over_answer` only checks that the exclusion sentence exists. It does not check that `/answer` is absent from an owner-only list, which is the task criterion. Assert that every line of the ADR that mentions `hand-over/answer` also says "not owner-only" or "does not call it".
2. `test_adr_lists_hand_over_request_as_owner_only` reads only the text before "## Options considered". The Decision section (the four callers) is untested, so it can drift. Add an assertion for it.
3. (Minor) `test_adr_stays_proposed` is a substring check. Prefer comparing the status line exactly, so a stray string elsewhere cannot satisfy it.
