# Code review 1: use-card-width-beside-prose-at-wide-screens (57cfef9)
Verdict: CHANGES REQUESTED (minor)

Findings
1. (low) Magic constants in tests/ui/test_use_card_width_beside_prose.py: `* 0.1` (fill tolerance) and `100` in `/ hundredChars * 100` and the JS `width:100ch` probe are inline; name them (e.g. CARD_FILL_TOLERANCE_RATIO, reuse MAX_READING_LINE_CHARS in the JS via argument). Viewport sizes 1920/1080 inline in the test body: name them. TWO_COLUMN_MIN_WIDTH is only used in an assert; the CSS repeats 1536px literally in the media query (CSS media queries cannot read custom properties; acceptable, but note the duplicate).
2. (low) Comments: none in code. Template version-history comment v89 is allowed. Clean.
3. (low) Naming: `.section-prose` and the `--prose-column-*` variables are fine; CONTEXT.md has no term for "prose column"; consider adding one if the team wants it. Not blocking.
4. (info) Docs: agents/ui-inventory.md line ~986 updated. coop-api.md and architecture.md flags unaffected (CSS only): in sync.
5. (info) Test file name has no ADR number; the task has no ADR, and the sibling test_wide_screen_utilization is unnumbered too. Consistent.
6. (info) ADR: not needed. Pure presentation change, no architecture, API or state change; reversible by CSS.
7. (info) Config: the column count and gap are CSS custom properties in the template, not config.yaml; that matches how --reading-line-max is handled. Acceptable.
8. (info) Mutation and red-first checks passed (see review-feature-1.md).
