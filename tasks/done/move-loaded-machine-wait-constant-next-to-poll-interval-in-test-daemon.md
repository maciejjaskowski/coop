---
ui_principle: No surprises
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
priority: P2
---

# Move LOADED_MACHINE_WAIT_SECONDS next to TEST_POLL_INTERVAL_SECONDS in test_daemon.py

## Problem
In `scripts/bridges/test_daemon.py`, `LOADED_MACHINE_WAIT_SECONDS` sits apart from the other constants after extra blank lines (code review 1 nit 2, `tasks/done/harden-hand-over-route-tests-and-docs/reviews/review-code-1.md`).

## Acceptance criteria
- [ ] `LOADED_MACHINE_WAIT_SECONDS` is defined directly next to `TEST_POLL_INTERVAL_SECONDS`, with no extra blank lines.

## Test plan
- `.venv/bin/python -m pytest -q scripts/bridges` passes (no behaviour change).

## Implementation
- `scripts/bridges/test_daemon.py`: `LOADED_MACHINE_WAIT_SECONDS` now sits directly under `TEST_POLL_INTERVAL_SECONDS`, no blank lines between.
- Tests run: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` passed (no behaviour change).
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
