# Feature review 1 - ui-polish-and-i18n-sync

Verdict: APPROVED

1. wrap-long-phone-layout-bullet-in-ui-inventory (a027faa): met. The first line of the "Phone layout" bullet is now 3 lines (<= 85 columns); words unchanged; the diff touches only that bullet and the task file. Docs only (backend suite 658 passed).
2. announce-instruction-limit-hint-and-describe-new-variant-button (5498247): both criteria met. `#instr-limit-hint` has `role="status"` (en and pl tests). `#instr-new` has `aria-describedby="instr-limit-hint"` only while disabled at the limit, so no dangling id. Template v133 bumped with history entry; ui-inventory updated. Full test_0056 file: 32 passed.
3. Non-blocking: a status region created together with its text is not announced by every screen reader. The task asks for exactly this, and the implementer logged it as open. Needs a human screen reader check (follow-up task if wanted).
4. Non-blocking: the contrast and overflow tests (4 widths) go beyond the acceptance criteria. They are useful and pass.

Mutation checks (minimal clone, each mutant run twice, clone deleted): role removed -> 2 fail; describedby removed -> 2 fail; describedby set also below limit -> 1 fail; hint colour slate-300 -> 4 fail (contrast tests). All killed both times.
Other runs: `pytest -p no:tach --ignore=tests/ui` 658 passed; `-q scripts` 2 failed (expected stale CSV); `tach check` ok.
