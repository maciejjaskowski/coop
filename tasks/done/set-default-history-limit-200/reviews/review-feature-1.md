# Feature review, round 1: set-default-history-limit-200

Commit reviewed: f008d27 (branch task/set-default-history-limit-200).

## Verdict: CHANGES REQUESTED

The backend and docs part is correct. The task is not complete: acceptance criterion 4 (UI note) is not done, and ADR 0050 itself requires it.

## Acceptance criteria

1. config.yaml `history.max_entries: 200` - MET. `config.yaml` changed 0 to 200 (the only code-side change). 0 still means unlimited (`storage.py` ~L777 only trims when limit > 0; test `test_zero_max_entries_keeps_all_versions`). Env override `INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES` unchanged (existing test `test_history_max_entries_keeps_newest` covers env/override path; ADR line 19 documents it).
2. ADR 0050 amended - MET. Already on `upgrade`: line 19 "default 200 ... 0 = unlimited", line 24 "decision of the product owner, 2026-12-06 ... it was 0", old "grows without limit" sentence gone.
3. Trim on next write only, stated in ADR and coop-api.md - MET. ADR line 24 and `agents/coop-api.md` line 53 say it. Test `test_overlong_stored_history_is_cut_on_the_next_write_and_not_before` covers 300 stored: read leaves 300, next PUT cuts to newest 200.
4. UI shows when history was trimmed - NOT MET (see below).
5. architecture.md and coop-api.md match new default - MET (architecture.md line 57, coop-api.md line 53).

## Key question: is the UI part required?

Yes. Two sources:
- Task file AC 4 is an unchecked box with explicit text: the history view says older versions were removed; if no trimmed-count is stored, it says "older versions may have been removed" when the count is at the limit. Test plan also has a UI line (trimmed target shows note, below-limit target does not).
- ADR 0050 Consequences (line 24) states as fact: "The history view says when versions were removed." Without the UI, the ADR text is false.

The implementer also states ADR says no trimmed-count is stored (I could not find that exact sentence in ADR 0050; the fallback "may have been removed" text applies either way and is what the task prescribes).

Why it is a real gap: with default 200, a user who sees "Version 1" in the history view believes it is the first ever version. After trimming, numbering shifts (CONTEXT.md "Version" says so) and nothing tells the user. This is the visible side effect of the new default.

## Recommendation: split into a follow-up task (not a bare rejection)

The backend slice is correct, tested and self-contained; merging it alone is safe, but ADR 0050 would stay inaccurate until the UI lands. Recommended:
- Option chosen: ask the orchestrator to either (a) keep this task open and add the UI slice, or (b) preferably, split. Create follow-up task `history-trimmed-note` (ui team-mate, ui_principle Compression, adr 0050) with the AC 4 text and the test-plan UI line, and tick/remove AC 4 from this task. Reason: the UI needs the limit value, and no endpoint exposes it (no config endpoint; `grep` finds no `max_entries` in `_template/doc.html`). That needs a small backend change (expose `history.max_entries` to the page, e.g. a field in the doc state/history response or a template variable like `SENSITIVE_MODE`) plus a UI change. It is a different role (UI team-mate, backend team-mate) from this config change, and the follow-up must be an explicit task, not a note in "Implementation".
- If the orchestrator does NOT split: verdict stays CHANGES REQUESTED until the UI note exists and the ADR statement is true.
- Either way, until the follow-up lands, soften ADR 0050 line 24 or mark the dependency (for example "(UI note: task history-trimmed-note)"), so the ADR does not claim behavior the product lacks.

## Tests

- Full suite, run outside sandbox: `.venv/bin/python -m pytest -q -p no:tach` -> 304 passed, 1 skipped.
- Fail-without-fix, verified by me: reverted `config.yaml` to `max_entries: 0` and ran `tests/test_0050_history_and_version_search.py` -> 3 failed (`test_default_history_limit_read_from_config_yaml_is_200`, `test_history_one_over_the_default_limit_drops_the_oldest_and_keeps_order`, `test_overlong_stored_history_is_cut_on_the_next_write_and_not_before`), 14 passed. File restored with `git checkout config.yaml`; no code was left changed.
- Test quality: boundary at 199+1 = 200 (nothing dropped) and 200+1 (oldest dropped, order and newest kept) are meaningful. The "exactly 200 stored, nothing dropped" case is covered via 199 seeded plus the write. Two tests (at-limit, zero-unlimited) pass without the fix by design (they guard behavior, not the default).
- Config default vs env override: default test reads `storage.HISTORY.max_entries` from the real `config.yaml`; env override is only covered by the pre-existing test (no new default-vs-env test). Minor, not blocking.
- Note: the test touches `storage.HISTORY` via monkeypatch for the 0 case; fine.

## Other observations

- Diff scope is tight (config.yaml, tests, task file, prioritized.csv row removed).
- The implementer's "Fail-without-fix: 3 new tests fail" claim is confirmed.
- No stray files left by me (a temporary `config.yaml.bak` was deleted).
