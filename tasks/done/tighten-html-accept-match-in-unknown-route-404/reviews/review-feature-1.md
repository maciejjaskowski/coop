# Feature review 1: tighten-html-accept-match-in-unknown-route-404 (commit 7b94647)

## Acceptance criteria
- `/api` and `/api/x` return JSON for every Accept: PASS. Test `test_api_paths_return_json_for_every_accept` covers `/api`, `/api/x`, `/api/no-such-route` x 4 Accept values (browser, `TEXT/HTML`, `text/html;q=0`, `application/json`); asserts 404, JSON type, error body.
- `TEXT/HTML` gives HTML; `text/html;q=0` gives JSON: PASS (`test_uppercase_html_accept_gets_html_404`, `test_html_accept_with_zero_quality_gets_json_404`).
- Valid doc with missing asset, both Accept cases: PASS (two tests, `/<doc>/missing.png`).
- Status stays 404: PASS (asserted in every new test).

## Test plan
- Suites: backend 386 passed; `scripts` 111 passed; `scripts/bridges` 91 passed (no flake seen).
- Mutation check on `git archive` copy with `routes_docs.py` reverted to HEAD^: exactly 4 failures (`/api` with browser Accept, `/api` with `text/html;q=0`, uppercase test, zero-quality test). Matches the 4 listed tests.
- Header probes of `accepts_html` (manual): empty -> False; `q=abc` -> True (treated as 1); `q=1.5` -> True; `q=-1` -> False; `q=` -> True; `q=nan` -> False; `q=inf` -> True; `; q = 0` and `Q=0` -> False; `text/htmlx` -> False; `text/html,;;;,,` -> True; 5 MB header -> no error, linear; `*/*` -> False (documented limit).
- Docs: `agents/coop-api.md` matches the behavior. UI N/A.

## Notes (non-blocking)
1. `q=abc` and `q=` count as q=1 (lenient); documented in task. Acceptable.
2. No explicit unit tests for `q=abc`, `q=1.5`, `q=-1`, or spaces; behavior is correct but unpinned. Optional.

APPROVED
