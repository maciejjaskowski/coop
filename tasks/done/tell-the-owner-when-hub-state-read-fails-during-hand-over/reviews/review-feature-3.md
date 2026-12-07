# Feature review 3 - APPROVED
Commit afcf1ca. Both round-2 low findings are resolved.
- The state-read-failure test asserts the exact reason text `(the bridge could not read the hub state to check the request)` and asserts the raw error `state unreachable` is absent.
- Mutant `+ str(e)` on the reply reason: killed (the state-read test failed on 2 runs, in a git archive copy).
- Mutant "post the reply even when the hub refused the answer": killed (the replayed-done test failed on 2 runs).
- agents/coop-api.md: the 404/409 sentence is wrapped like the lines around it.
- Tests: pytest (not ui) = 509 passed, 7 failed (known test_token_usage noise). scripts = 152 passed, 1 failed (known test_free_port). tach check passes.
