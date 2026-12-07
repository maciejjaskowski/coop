# Feature review 2: listener-stop-ux (rework commit 8f2981b)

Verdict: APPROVED

1. The medium finding (hint false positive from padding) is fixed. `updateListenersMoreHint()` now measures the last child bottom against the list client box (clientTop, scrollTop). Three all-visible cases (375 px with 3 and 4 listeners, 768 px with 6) keep the hint hidden.
2. The clipped case still shows the hint at 375 and 1440 px. `MANY_LISTENERS` 20 -> 60 is legitimate: at 1440 px 20 entries fit in two rows, so hiding the hint there is correct. 60 entries clip at both widths.
3. Tests: backend 616 passed; `tach check` ok; UI file 37 passed.
4. Mutation checks (minimal copy, each twice, hint tests only): old scrollHeight formula, 3 fail both runs (the new all-visible cases); hint always shown, 5 fail both runs; hint never shown, 4 fail both runs. Copy deleted.
5. Low: the hint states the total count, not the hidden count (already noted by the author). No block.
