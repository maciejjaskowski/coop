# Feature review 1: fix-lost-toggle-on-poll-rerender (commit 0d58655)

## Acceptance criteria
- A toggle made during a re-render is kept: PASS. `commitLiveCollapseIn()` saves any live `open` that differs from `__appliedOpen` before a section's html is replaced. The old element's late `toggle` event then does nothing (`el.open === el.__appliedOpen`).
- No change to storage shape: PASS. Entry is still `{collapsed, seen}` keyed by section id (same body as the old handler).

## Evidence
- Repo file `tests/ui/test_collapse_controls_and_persisted_state.py`: 37 passed (incl. the new test, both directions).
- Mutation check (git archive copy, both `commitLiveCollapseIn(...)` calls in `selectSectionTab` and `renderSectionsInto` removed): the new test fails for `[True]` and `[False]`. The fix is the cause.
- Real-mouse race (throwaway pytest, not committed): a real `locator.click()` on the summary, with a `setTimeout(0)` listener that runs `render()` after the click, at 375/768/1440, open->collapsed and collapsed->open. Fixed code: 6/6 pass (DOM state, localStorage `collapsed`, and state after reload all follow the click). Mutant: 6/6 fail (`assert True is not True` / `False is not False`), so the race is really exercised. A 1 ms delay variant passes on fixed code (12/12 total).
- Reload keeps state: asserted in each case.

## Other re-render paths
- Hide outdated / Collapse all / Expand all (`setSectionsCollapsed`): set `open`, `__appliedOpen` and storage together. No html is replaced, so no stale `toggle` problem. OK.
- Section tabs (`selectSectionTab`): fixed by the new call; correct by reading. No test covers it (low risk; same helper). Suggestion only, not blocking.
- Resolved sections: they go through the `renderSectionsInto` update branch (same call). OK.
- Nested `details[data-collapse-id]` inside a section: `commitLiveCollapseIn` uses `querySelectorAll`, so nested ones are covered. A details without `__appliedOpen` would be saved, but `applyCollapse` sets it for every `[data-collapse-id]` after each render, so none exists in practice.
- Enter branch (new section): nothing to commit. OK.
- Side effect (by design): the saved `seen` is the old `contentKey`, so a section the user just collapsed shows the red "updated" dot when the same re-render brought new content (see `screenshots/ui1-375-open-d0-2-after.png`). Correct behaviour.

Verdict: APPROVED
