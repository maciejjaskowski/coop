# Code review 1: change-markers-and-reply-evidence

Verdict: CHANGES REQUESTED (minor; no blocking defect in behaviour)

Checked: `git diff upgrade...HEAD` against agents/REVIEW_CODE.md and agents/dev-practices.md.
Backend tests: `.venv/bin/python -m pytest -q -p no:tach` = 288 passed, 1 skipped, 7 failed.
The 7 failures are all tests/test_token_usage.py with `PermissionError: Operation not permitted`
in socketserver (sandbox blocks local port bind). Not caused by this branch. UI tests not run (need browser and port bind).

## Passed
- Template version 58 -> 59 (max+1), changelog entry v59 present in the header comment.
- ADR 0055 is Proposed only; architecture.md index has 53, 54, 55 in order.
- CONTEXT.md keeps "Resolved section" (line 104) and adds Evidence and Change marker.
- coop-api.md, prd.md, ui-inventory.md, SKILL.md in sync with the code.
- No private cross-file imports in src. No code comments added in src or template JS. Timing constants are named.
- Evidence is escaped; non-http(s) urls are inert; malformed stored evidence is tolerated.

## Findings
1. tests/ui/test_0055_change_markers_and_reply_evidence.py:133, :136, :246: bare numbers `position={"x": 600, "y": 10}`. Name them (for example SUMMARY_CLICK_POSITION).
2. Same file, :81-86 (`test_marker_survives_reload_until_viewed`): the final `count() == 0` checks run right after `wait_for_selector("details[data-collapse-id]")`. A negative assertion without a wait for the first poll/baseline can pass before the marker would render. Wait for a positive signal first. Same weakness at :116-120 (`test_first_visit...`) and :171, :183 (corrupt storage).
3. Same file, :178: bare `>= 2` in the `article[data-section-id]` count. Name it or compute it.
4. Same file, :190: bare `7` as the wrong-typed viewed value. Name it.
5. Same file, :195-205: `parametrize("width", [NARROW_PAGE_WIDTH])` with one value is noise, and the page from `browser.new_page` is never closed.
6. Same file, :49-51 (`rewrite`, `reply`): responses are discarded, so a failed setup shows up later as a timeout. Assert `response.ok`.
7. Same file, :96-97: `.strip("- ").strip()` on the del/ins text is a fragile way to read the diff word. Compare exact text or a data attribute.
8. agents/ui-inventory.md (Change marker bullet): "at least 24 px" is also in the template CSS and in MIN_HIT_PX. Say that 24 is the WCAG 2.5.8 target size so it is not magic. Low priority.
9. src/interactive_docs/routes_comments.py:196: `body.evidence if bool(body.evidence) else None` can be `body.evidence or None`. Style only.
10. tests/test_0055_reply_evidence.py: no test for evidence on a status-only call (empty text) or with `kind: "thinking"`. Add one test to pin the behaviour.

No findings on config.yaml: the new values are UI-side constants, not hub settings.
