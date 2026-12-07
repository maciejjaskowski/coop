# Code review 2: listener-stop-ux (rework commit 8f2981b)

Verdict: APPROVED

1. `lastElementChild` is correct: the children of `#doc-listeners` are the label and the `.listener-item` spans; the `.no-listeners` case is guarded by `lastListeners.length > 0`; the hint element is a sibling, not a child. `.doc-listener` would be nested and need extra lookups, so the choice is sound.
2. No code comments added; names are clear. Literal `t("listeners.more_hint")` key. `LISTENERS_OVERFLOW_TOLERANCE_PX` is a named constant.
3. Tests: all new constants sit in the top block of the test file; `HeldStateResponse.wait_until_held` has a timeout (`HELD_WAIT_MS`, `HELD_POLL_MS`). The new test `test_adr_0056_hint_stays_hidden_when_every_agent_is_visible_in_the_capped_list` fails under the old formula (verified twice).
4. `agents/ui-inventory.md`: `listeners.stop_all` and `listeners.more_hint` are listed; the dangling "Resolve save error note" reference is gone.
5. Run results: backend 616 passed, `tach check` ok, UI file 37 passed.
6. Low nit: the long one-line `contentBottom` expression in `updateListenersMoreHint` could be split into a named helper. No block.
