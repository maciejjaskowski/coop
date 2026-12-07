# Code review, round 2: cover-api-hand-over-but-not-answer-in-adr-0057

Verdict: APPROVED

Checked `tests/test_cover_api_hand_over_adr_0057.py` (5 tests, 5 passed). Round-1 findings:
1. FIXED. `test_adr_excludes_hand_over_answer` now checks every line that mentions `/api/hand-over/answer` for "not owner-only" or "does not call it".
2. FIXED. `test_adr_lists_hand_over_request_as_owner_only` now also asserts the Decision section ("`POST /api/hand-over` call it").
3. FIXED. `test_adr_stays_proposed` compares an exact line of the ADR.
Also `test_adr_counts_four_endpoints` asserts no "all three" and "all four endpoints".

Mutation check (minimal copy in a `mktemp -d` dir, macOS `sed -i ''`, each mutant run twice, temp dir deleted, real worktree untouched):
- F. Add a Decision line saying `/answer` needs the marker: `test_adr_excludes_hand_over_answer` FAILS (2/2). Round-1 survivor is killed.
- "all four" to "all three": `test_adr_counts_four_endpoints` fails (2/2).
- Status to Accepted: `test_adr_stays_proposed` fails (2/2).
- Remove the hand-over call from Decision: `test_adr_lists_hand_over_request_as_owner_only` fails (2/2).
- Harden task says `/answer` is owner-only: `test_harden_task_matches_adr` fails (2/2).

Note: the amended commit also contains the round-1 review files. Acceptable.

Findings: none.
