---
ui_principle: No lost content
adr: [0017, 0052]
findings: [C-04]
severity: medium
---

# Persist drafts across reload

## Problem
Text the user types in a comment box lives only in memory. A reload, a browser crash or a closed tab erases every unsent comment. Long comments cost the user real effort, so this is a direct loss of content. (The page already keeps drafts during live updates: finding C-01 holds.)

## Evidence
- C-04: tasks/review_ui/screenshots/c-draft-after-reload-1440.png
- C-01 (holds, must not regress): tasks/review_ui/screenshots/c-draft-during-update-1440.png

## Acceptance criteria
- [ ] Every keystroke in a comment box saves the draft to localStorage, keyed by doc slug and section id (debounce at most 300 ms).
- [ ] After a reload, all drafts come back in the correct boxes with the same text.
- [ ] A draft is deleted when its comment is confirmed by the server, and when the user clears the box.
- [ ] A draft is separate from the outbox: an unsent draft is not shown as a sent comment.
- [ ] The poll re-render still keeps the draft (C-01 test stays green).
- [ ] Drafts of one thread never appear in another thread.

## Test plan
- UI suite: Playwright types in two sections, reloads, asserts both texts return; sends one, reloads, asserts only the other remains.
- UI suite: regression for C-01 (new agent reply arrives during typing, draft is kept).
- No backend change expected, so no backend test.

## Notes
- Share the browser-storage module with offline-outbox-and-honest-send-status.
- Risk: sensitive text in localStorage. The repo has a sensitive-information mode (recent commit "no-store caching"); ask the product owner whether drafts must be skipped in that mode.

## Implementation

- Template version 54. `_template/doc.html`: `scheduleDraftSave()` on the comment box `oninput`, debounce `drafts.save_debounce_ms` (300 ms); empty box deletes its Draft at once; `pagehide` and hidden tab flush. `restoreDrafts()` runs at the end of `render()` and fills empty, unfocused boxes. `discardDraftIfSent()` runs when the hub confirms the comment.
- Storage key `<drafts.storage_key_prefix>:<doc slug>`, value = map section id -> text. Separate from the Outbox key. A Draft has no Send status and never shows as a bubble.
- Config: new `drafts:` section in `config.yaml`, `DraftsConfig` in `storage.py`, placeholder `{{DRAFTS_CONFIG}}` filled in `routes_docs.py` (same way as `{{OUTBOX_CONFIG}}`).
- ADR: `adr/0052-persist-drafts-in-local-storage.md` (Proposed). Docs: CONTEXT.md (Draft), ui-inventory, prd 4.2.2, architecture.
- Tests: `tests/ui/test_0017_persist_drafts.py` (7 tests): two drafts return after reload; draft typed just before reload; send one, only the other remains; clear box deletes Draft; Draft is not an Outbox entry or a bubble; Draft survives the poll re-render when an agent reply arrives (C-01); drafts of one doc never in another.
- Screenshots: `tasks/done/persist-drafts-across-reload/` (`before-reload-1280.png`, `after-reload-1280.png`).
- Known consequence (UI review, follow-up): after a reload with an unsent Outbox entry, the text shows twice, in the restored box and in the failed bubble. A second Send would duplicate the comment.
- Rework 1: a pending save is cancelled only when the box is cleared; `storedDrafts()` accepts only a plain object; new UI tests for typing during an in-flight send, failed send then reload, corrupted and unavailable storage.
- Open question for the product owner: skip drafts in sensitive mode? Now drafts are stored in every mode (like the Outbox). See ADR 0052.

## Review

Merge commit: e80fd49 (ADR [0052](../../adr/0052-persist-drafts-in-local-storage.md), template version 54).

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 (ff172b9) | Changes requested | Changes requested | Approved (7 passed, 3 non-blocking notes) |
| 2 (dce85eb) | Approved (2 optional nits) | Approved | Approved (15 passed) |

Rework (dce85eb): a pending save is cancelled only when the box is cleared or holds the sent text (text typed during an in-flight send was lost on reload); `storedDrafts()` accepts only a plain object (`null` threw in `render()`); `coop-api.md` documents the `drafts` config section; the ADR states trimmed-equality deletion; 8 new UI tests (typing during in-flight send, failed send then reload, five corrupted values, unavailable storage).

Reports: [feature 1](persist-drafts-across-reload/reviews/review-feature-1.md), [feature 2](persist-drafts-across-reload/reviews/review-feature-2.md), [code 1](persist-drafts-across-reload/reviews/review-code-1.md), [code 2](persist-drafts-across-reload/reviews/review-code-2.md), [UI 1](persist-drafts-across-reload/reviews/review-ui-1.md), [UI 2](persist-drafts-across-reload/reviews/review-ui-2.md). Screenshots: [before](persist-drafts-across-reload/before-reload-1280.png), [after](persist-drafts-across-reload/after-reload-1280.png), reviewer shots in `persist-drafts-across-reload/reviews/`.

### Follow-ups

- Duplicate text after reload with a pending Outbox entry (todo: `fix-duplicate-text-after-reload-with-pending-outbox`).
- Sent comments not re-rendered after reload; verify on base first (todo: `verify-sent-comments-rendered-after-reload`).
- Send button clipped at 375 px by the `min-w-[22rem]` first column; pre-existing (todo: `fix-send-button-clipped-at-375`).
- Sensitive mode: decide whether drafts and the Outbox are skipped (todo: `decide-sensitive-mode-for-drafts-and-outbox`).
- Test timing for the in-flight test is not deterministic, and its `while not held` wait loop has no bound (todo: `harden-persist-drafts-test-timing`).
- Manually collapsed normal sections reopen after reload (pre-existing); folded into `collapse-controls-and-persisted-state`.
- UI suite was not run by the feature and code reviewers (no Playwright in their venv); the UI reviewer ran it.
