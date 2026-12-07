# Feature review 1: change-markers-and-reply-evidence

Verdict: APPROVED (no blocking findings; 4 non-blocking notes)

Checked: task Implementation section, ADR 0055, diff vs upgrade (HEAD 9a192ea).
Ran: backend `pytest -q -p no:tach` = 295 passed, 1 skipped. UI file `tests/ui/test_0055_change_markers_and_reply_evidence.py` = 22 passed.

## Acceptance criteria
- "updated Xm ago" badge until viewed: met (`changeMarkerHtml`, `isChangedSinceView`; reload test; re-appears after a new rewrite).
- One click shows diff against previous version: met (`viewChange` -> `renderDiff(history[-1].html, html)`; test asserts `del`=beta, `ins`=delta; opens collapsed section; keyboard + 24 px hit area tested).
- Contents list marker: met (`.toc-change-marker`; test asserts changed vs unchanged section).
- Optional evidence on reply; no change without it: met (backend omits key; UI test asserts no `.reply-evidence`).
- Section-id link opens in-app; non-http(s) inert: met (test asserts the section opens and URL unchanged; `javascript:` and unknown id inert; hostile quote escaped).
- SKILL.md asks for evidence: met (step 7 bullet; backend test checks `/api/instructions`).
Tests assert behavior (outcomes, not implementation) and were shown to fail without the change.

## Open questions (product owner)
1. Marker clearing on explicit open only: sound; ADR 0018 poll-clear would hide it before the user sees it. Scroll-into-view alternative is reasonable to defer.
2. First visit baselines everything: acceptable, but a new reviewer sees no markers for earlier rewrites. Owner decision; documented in ADR.
3. Per-browser state: acceptable, documented. Consequence: marker returns on another browser/profile.
4. No evidence cap, no `kind`: inference from field is fine. A cap is advisable (see note 1).

## Non-blocking notes
1. Evidence list has no size or per-field length cap (backend accepts any number of items/any quote length). Suggest a cap (for example 20 items) as a follow-up; not required by the task.
2. `html_ts` has one-second resolution. Two rewrites in the same second after the user viewed the first would keep the same `html_ts`, so no new marker. Rare; ignore or compare against `history.length` too.
3. A first body written into an empty section creates no history (by design in `rewrite_section_html`), so no marker/diff appears for it. Matches "previous version" wording; mention to owner if first-fill should also be marked.
4. Diff open state (`changeDiffOpen`) is in memory only: after reload the marker is gone and the diff cannot be reopened from the page (history panel still works). Matches "until the user views it"; just be aware.
