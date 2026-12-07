# Code review 1: fix-duplicate-text-after-reload-with-pending-outbox (HEAD bc1ba2d)

Verdict: APPROVED (two optional nits, no blockers)

## Checked
- `isUnsentOutboxText` + guard in `restoreDrafts` (`_template/doc.html`): minimal, correct.
  - Trim: entries are stored trimmed (`submitComment` trims; `restoreOutbox` keeps stored text); the helper trims the Draft text. Matches `discardDraftIfSent` semantics.
  - Per section: reads `pendingComments[sectionId]` only.
  - Order: `restoreOutbox()` (line ~4263) fills `pendingComments` before the first `restoreDrafts()` use at end of `render()`; entries restored as "failed", so the `!== "sent"` filter holds.
  - Sensitive mode: Drafts are not stored there, so the guard is not reached. memoryStore path unaffected. No `readContentJson` change needed.
  - No code comments added; no magic constants.
- ADR 0052: only the Consequences bullet changed, marked as amendment with date and task; status line untouched. Accurate (Draft stays stored until hub confirms, later Draft differs and is restored).
- CONTEXT.md Draft entry and `agents/ui-inventory.md`: accurate, name `isUnsentOutboxText()` and v62.
- Template header v62 + changelog entry present.
- Tests (`tests/ui/test_0017_persist_drafts.py`, file name matches ADR 0052's test family; test_0017 file covers ADR 0017 too): names describe behaviour.
  - Mutation (temp removal of the guard line, then `git checkout`): `test_failed_send_then_reload_shows_text_once_in_bubble_then_clears_both` fails with `'first draft text' == ''` (right reason); 15 others pass. The new "typed after failed send" test passes without the fix by design (guards against over-skipping).
  - 3 runs of the file: 16 passed each (59 s, 72 s, 78 s). Slowest single test 3 s; one outlier 19.8 s in one run (`test_corrupted_stored_drafts_do_not_break_the_page[{not json]`, pre-existing, not touched by this task, load-related). New tests use `wait_for_selector` plus the existing `SAVE_WAIT_MS` debounce wait; no new sleeps beyond that pattern.
  - Backend `.venv/bin/python -m pytest -q -p no:tach`: 308 passed, 1 skipped.
- Screenshots: `screenshots/reload-failed-bubble-and-new-draft-1440.png` and `-375.png` present (plus UI reviewer's review-ui-* files, untracked).
- Template version collision at merge: expected, not a finding.

## test_0017_sent_comment_rendering.py deselected
Cause: the file has no `pytest.mark.ui` marker (no `pytestmark`), and `pytest.ini` has `addopts = -m "not ui"`, so with `-m ui` all 3 tests are deselected (collected 3, selected 0). Not a skip; they run only in default runs if their dependencies exist. Pre-existing (file last touched in 4fea81f / 87cdfe7), unrelated to this task. Suggest follow-up task: add `pytestmark = pytest.mark.ui` or confirm it should run in the default (non-ui) suite despite needing Playwright.

## Nits (optional)
1. CONTEXT.md Draft entry: the new sentence is inserted mid-line, leaving a ~80+ char line and the Sensitive mode sentence glued on; re-wrap.
2. `agents/ui-inventory.md`: the line with `(isUnsentOutboxText()...` and `Draft is deleted when the hub confirms` runs long; re-wrap.
