---
ui_principle: none
adr: []
findings: []
severity: low
---

# Parametrize Accept q-value edge cases and reject non-finite q

## Problem
`accepts_html` in `routes_docs.py` has no parametrized test for q-value edge cases. A non-finite `q` such as `inf` is not rejected. `*/*` and `text/*` are not handled.

## Evidence
Reviews of `tighten-html-accept-match-in-unknown-route-404` (batch 15), `tasks/done/tighten-html-accept-match-in-unknown-route-404/reviews/`.

## Acceptance criteria
- [ ] One parametrized test covers q-value edge cases (`q=0`, `q=0.0`, missing, unparsable, `inf`, `nan`, above 1).
- [ ] A non-finite `q` is not accepted as a HTML preference.
- [ ] Decide and document whether `*/*` and `text/*` count as HTML.

## Test plan
- The affected test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 15 reviews.

## Implementation
- `accept_quality` (`routes_docs.py`) returns `REFUSED_ACCEPT_QUALITY` (0.0) for a non-finite `q` (`inf`, `-inf`, `nan`), so such a range is not an HTML preference. Empty or unparsable `q` still counts as 1; `q` above 1 is accepted; negative `q` is refused (not above 0).
- Decision: `*/*` and `text/*` do NOT count as HTML. Only an explicit `text/html` range does, so API clients (curl, `*/*`) keep the JSON error. Documented in `agents/coop-api.md`.
- New `tests/test_accepts_html_quality_values.py`: one parametrized test, 19 cases (`q=0`, `0.0`, missing, empty, unparsable, `inf`, `-inf`, `nan`, negative, above 1, case and spacing, `*/*`, `text/*`, mixed ranges).
- Tests run: new file alone 5 times (19 passed each); `pytest --ignore=tests/ui` 445 passed; `scripts` 111 passed; `scripts/bridges` 91 passed.
- Open questions: none. Limitation: `q` above 1 is not clamped or rejected (RFC 9110 forbids it, treated leniently).

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change; `review-ui-1.md` says nothing to review). No round 2. Reports in `tasks/done/parametrize-accept-q-value-edge-cases-and-reject-nonfinite-q/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so the `_template/doc.html` header stays at v97.
