# Code review 2: use-card-width-beside-prose-at-wide-screens (78d8d77)
Verdict: APPROVED

Round 1 findings
1. Test magic constants: FIXED. Named: MAX_READING_LINE_CHARS, READING_LINE_ROUNDING_CHARS, READING_LINE_PROBE_CHARS (passed into JS), WIDE_VIEWPORT(S), NARROW_VIEWPORTS, MIN_SPLIT_DISTANCE_PX, MAX_COLUMN_GAP_PX, etc. No inline literals left in assertions.
2. Comments: none in code. The v89 history entry is exempt.
3. Docs: agents/ui-inventory.md updated to "long section prose in two columns when its card is at least 1200 px wide". In sync. coop-api.md and architecture.md flags unaffected (CSS/template only).
4. XSS: isLongProse only measures text length (tags stripped by regex) and picks a class name; its result is never inserted as HTML. s.html is inserted as before. Safe.
5. Constants: LONG_PROSE_MIN_TEXT_CHARS = 1500 named once (JS). Container width 1200px appears once as a CSS literal in @container (container queries cannot read custom properties) and once in prose in the history entry and ui-inventory. Acceptable. Column count and gap are CSS custom properties.
6. Deleted lines: no unintended deletions in _template/doc.html (see feature review 2).
7. ADR: not needed. Test file naming matches sibling unnumbered tests.

Non-blocking
- break-inside rules are untested (mutation deleting them leaves 14/14 green). Consider a test with a list/paragraph at the column boundary.
- `.section-prose > *` overflow-wrap also applies below 1200px (harmless, helps narrow cards).
- Task file says 12 tests; actual 14.
