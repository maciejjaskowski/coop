# Feature review 2: stop-agent-from-the-thread (commit b22aeee)

Verdict: APPROVED

Checks: backend 445 passed (7 token_usage tests fail only inside the sandbox, socket bind; pass outside); scripts 111 passed; UI file test_0011_0056 17 passed. Mutation on a `git archive` copy: `stopped = res.ok` -> `stopped = true` makes `test_failed_clear_keeps_the_listener_and_does_not_throw` fail (killed).

Acceptance criteria: all four met (list with silent mark; stop uses the existing `/api/listeners/clear` and appends one `stop_listening` line; empty state "no agent watches this thread"; no confirm, disabled until call ends). Consistent with ADR 0011 (same endpoint and effect as home x) and ADR 0056 (shared wording, no new endpoint).

Round 1 findings:
- F1 focus lost on poll: FIXED. List is updated in place keyed by agent_id; tests for focus after poll (6 s) and after a join pass.
- F2 stopListener ignores response: FIXED. Removal only on `res.ok`; rejected fetch caught; test covers 500 and abort, no pageerror.
- F3 reappearance for one poll: accepted limit, documented.
- F5 silent colour: unchanged, accepted.
- F6 merge watch: still applies (version 101, catalog keys, ui-inventory section 18).
- Header height: FIXED. min-height and capped scrollable max-height; test asserts none/one equal and 9 listeners <= 2x.

## Findings
1. (Nit) After a failed clear the button just re-enables with no message. Acceptable for an owner action; a toast would help later.
2. (Nit) Version 101 will clash with the hand-over task at merge; renumber then (already noted in the task).
