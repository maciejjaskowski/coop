# Code review 1: fix-long-title-overflow-and-doc-list-clipping (be14173)

Checked against agents/REVIEW_CODE.md.

- Comments in new code: none in index.html or the new test. The v88 note in `_template/doc.html` follows the existing changelog convention of that file. OK.
- Magic constants: the new test names every number (widths, lengths, tolerance, timeout) as a module constant. The Tailwind literal `max-w-[calc(100%-1rem)]` encodes the 16 px toggle width (`w-4`); it is CSS, so config.yaml does not apply. Acceptable.
- agents/coop-api.md: no API change; in sync.
- agents/architecture.md implementation flags: none touched; in sync. agents/ui-inventory.md is updated for both index.html and the doc template.
- Test file name: `tests/ui/test_0051_long_title_containment.py` matches ADR 0051 (sanitize-rendered-markdown), same family as test_0051_long_tag_containment.py. `scripts/check_adr_test_coverage.py` lists only unrelated ADRs (0023, 0025, 0042).
- The two backend tests asserting the exact `<h1>` string were updated with the new class list.
- Tests: 6 of 8 fail without the fix; 4 mutants all killed. Backend 370, scripts 111, bridges 91 pass.
- The unread dot is now inside the truncating title span; it is the first child, so the ellipsis never hides it.

Findings (non-blocking):
1. The class string `min-w-0 break-words text-xl font-bold` is duplicated in two backend tests and the template. A shared test constant would mean one edit for the next class change.
2. Merge-conflict risk in index.html with fix-landing-page-horizontal-scroll-at-375 (see review-feature-1.md).

VERDICT: APPROVED
