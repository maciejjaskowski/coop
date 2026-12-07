# Feature review 1: ui-test-gaps

Verdict: APPROVED

Runs (branch task/ui-test-gaps): backend 637 passed; scripts 170 passed, 2 failed (known stale CSV); scripts/bridges 117 passed; tach check OK. UI files one at a time: stop-listener 13 passed; sticky header/scroll spy 42 passed; card width 18 passed; search box placeholder fit 6 passed, 4 skipped (screenshot tests).

Mutations (minimal copy, each twice, copy deleted):
- Task 1: hide bar stop at exactly 768 px: only [tablet] fails (twice). A plain max-width 768 mutant also fails phone, so only the exact-768 mutant isolates the new case.
- Task 2: 900 px spacer above the columns: the test fails twice.
- Task 3: delete all break-inside lines: p, blockquote, ul, ol cases fail, twice.
- Task 4: literal placeholder= (twice) and literal aria-label= in the search input: the no-literal test fails.
- Task 5: not re-mutated; code read, assertion is correct.

Findings
1. (low, non-blocking) Task 2: the new bound (heading bottom <= viewport height 720) is weaker than 400 px but is the real user intent (first real section visible without scrolling) and still catches large added height. Coupled to the 720 px viewport in open_thread; acceptable.
2. (low, non-blocking) Task 3: pre and li selectors stay untestable (pre spans all columns; li always inside a parent with its own rule). Acceptable. Recommend a follow-up product task to remove the pre and li selectors from the break-inside rules in _template/doc.html.
3. (low, non-blocking) Task 4: the check relies on a single-line input tag with id thread-search-input; a rename fails loudly with AttributeError.
4. Acceptance: all five tasks meet their acceptance text.
