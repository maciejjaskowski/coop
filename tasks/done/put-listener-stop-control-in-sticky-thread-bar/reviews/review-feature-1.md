# Feature review 1 - put-listener-stop-control-in-sticky-thread-bar (commit 6b74e0b)

Verdict: APPROVED

## Checked
- Task asks for a compact stop control in the sticky thread bar, tested at 375 and 1440 px. Done: `#thread-bar-stop-listeners` at the right end of `#thread-bar`, glyph plus Listener count, hidden when none listens, stops all Listeners via the existing `POST /api/listeners/clear` (`stopListener` reused). Parity with the header stop list: same endpoint, same stopped/failed announcements, same focus rules (move on success, return on failure), 44 px target at <=768 px, indigo focus ring.
- Backend 505, scripts 151, bridges 112 passed; `tach check` clean.
- New UI file: 12 passed.
- `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` fails also in /Users/maciej.jaskowski/Projects/coop-worktrees/upgrade (537.25 < 400). Confirmed, not caused by this task.
- Mutants on a `git archive` copy, each run twice with identical results: always visible (2 tests fail), stops only first listener (3 fail), remove disabled-while-running (1 fail), remove focus move to search (1 fail). All caught.

## Findings
1. (low) The control stops all Listeners at once; no per-agent choice from the bar. Documented in Implementation as a deliberate limit; per-agent stop stays in the header. Not blocking.
2. (low) Bar control shows only "glyph + count" with no visible text; the name is in aria-label and title only. Acceptable for a compact control.
3. (low) No sticky/visibility test at 768 px (only overflow/touch checks there). Not blocking.
