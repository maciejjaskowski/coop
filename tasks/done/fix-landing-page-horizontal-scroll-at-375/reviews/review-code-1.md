# Code review 1: fix-landing-page-horizontal-scroll-at-375

Commit 61b6931, per agents/REVIEW_CODE.md.

- Code comments: none added in index.html or the test.
- Magic constants: the test names all values (PHONE_WIDTH, TABLET_WIDTH, LEFT_PANE_WIDTH_PX, SUBPIXEL_TOLERANCE_PX, ...). index.html uses Tailwind classes only. No config.yaml need.
- agents/coop-api.md: no API change, in sync.
- agents/architecture.md flags: no change, in sync.
- agents/ui-inventory.md section 1.1: updated and matches the classes.
- Test file naming: adr is none, so no ADR number is required. Name matches existing non-ADR files (for example test_contents_panel_layout.py).
- Tests pass and fail on revert of index.html (mutation on git archive copy). Backend 370 passed. Real worktree not mutated.

Findings (non-blocking):
1. Optional: re-wrap the long line in agents/ui-inventory.md section 1.1 ("re-renders the entire list HTML ...") to the surrounding column width.

APPROVED
