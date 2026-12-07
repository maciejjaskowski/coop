# Feature review 1: use-card-width-beside-prose-at-wide-screens (57cfef9)
Verdict: CHANGES REQUESTED

Criteria
1. Useful content right of prose at 1920: MET for long cards (1920 screenshot: two balanced columns fill the card, no empty right 40%). Weak for short cards (see 2). The task allowed "prose in two columns", so the choice is valid.
2. Reading line <= 100ch: MET (each column capped; test asserts it).
3. Sticky-thread-header tests pass: MET per task report; the change does not touch sticky code.

Findings
1. (medium) Multi-column board not tested. #columns can hold several columns (add-column left/right). At >=1536 px viewport each card can be about half width, and 2 CSS columns then give about 350 px lines (about 45ch): worse reading than before. The media query uses viewport width, not card width. Test only seeds a single column. Fix: use a container query on the card/column, or test and handle the multi-column case.
2. (low) Short cards (a few lines) fill column 1 only, so the right half stays empty; criterion 1 is not met for them. Accept as a known limit, or use column-fill/min-height guard.
3. (low) Reading order runs down column 1 then column 2; a tall card makes the reader scroll twice. Accepted limit, documented.
4. (low) No break-inside rule: paragraphs, list items, blockquotes and code can split across columns (a paragraph's lines appear at the bottom of column 1 and top of column 2). Consider break-inside: avoid on li/blockquote/p.
5. (low) Full-width children (table, pre, div, svg...) split the card into bands; any div (also non-diagram) spans. Acceptable; short note exists in the task file.
6. (info) Template v89 vs upgrade max: non-blocking, merge agent renumbers.

Verification run
- New test file: 4 passed on 57cfef9.
- Red-first: git archive of parent 57cfef9~1 plus the new test: 1 failed (two-columns-at-1920), 3 passed (narrow tests pass trivially, as expected). Red confirmed.
- Mutation A (column-count: 1): 1 failed. Mutation B (breakpoint 1536 -> 1000): 1 failed (1440 case). Both caught.
