---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P3
---

# Scan scripts/bridges tests in the ADR test coverage check

## Problem
`scripts/check_adr_test_coverage.py` scans only `tests/`, so it never sees `scripts/bridges/test_pi_rpc.py` (feature review 1, finding 1).

## Acceptance criteria
- [ ] The check also scans test files under `scripts/bridges`.
- [ ] A bridge test with a wrong ADR number is reported.

## Test plan
Add a test in `scripts/` for the check; run it.
