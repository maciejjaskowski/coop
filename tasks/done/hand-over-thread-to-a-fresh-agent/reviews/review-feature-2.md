# Feature review 2: hand-over-thread-to-a-fresh-agent (commit dd3d3c6)

Verdict: APPROVED

Tests (real worktree, no edits). Backend: 455 passed (7 fail in the sandbox on socket bind in test_token_usage; all pass with sandbox off). scripts: 111 passed. scripts/bridges: 91 passed. UI file test_0056_hand_over_thread_to_a_fresh_agent.py: 17 passed (67 s).

Round 1 findings:
- UI 1 (44 px at 768): fixed; test covers 768 touch targets.
- UI 2 (Copied announced): fixed; own #copy-status live region, button label stable.
- UI 3 (timed-out wording, retry): fixed; "Hand over again" and "Stop X" without "note".
- UI 4 (misclick on stop while pending): fixed; two-click confirm, disarms after 5 s.
- UI 5 (purpose unclear): fixed; #hand-over-help and paste hint.
- UI 6 (clipped command): fixed; textarea grows, selection cleared.
- UI 7 (state cue): fixed; icon, border, tint, text kept.
- UI 8 (other listeners lose controls): fixed; two-listener test.
- UI 9 (proposal banner English in pl): fixed through catalog keys; pl test.
- Feature 1 (/api/instructions 404): acceptable for merge, with a condition. The last acceptance bullet is met only after edit-agent-instructions-in-the-ui merges. Merge that task first, or the merge agent adds the check. Non-blocking.
- Feature 2 (path-prefix base URL): low risk, follow-up.
- Feature 3 (stop is manual click): follows the ADR.
- Open limits judged: bridge ignores hand_over_request: acceptable, the skip and stop-after-timeout path exists; a follow-up task for bridge support is needed. ADR 0057 owner marker: acceptable, same state as sibling endpoints; the ADR 0057 task must cover /api/hand-over and must leave /api/hand-over/answer (agent endpoint) unmarked. Stop-button overlap and template version 101: merge agent aligns (merge stop-agent first, then rebase).

Acceptance criteria: all five are met (the fifth conditional on the instructions endpoint merge, see above). The rework added no regression in the backend, scripts or bridges suites.

Items:
1. (should, merge) Merge order: stop-agent-from-the-thread and edit-agent-instructions-in-the-ui before this task; keep one stop control and one template version.
2. (should, follow-up) Create tasks: pi-rpc bridge support for hand_over_request; add /api/hand-over to the ADR 0057 scope.
3. (nit) Onboarding base URL from request.base_url; note for proxy deployments.
