---
ui_principle: No lost content
adr: [0052]
findings: []
severity: medium
---

# Sensitive mode keeps Drafts and the Outbox in memory only

## Problem
**Drafts** and the **Outbox** are stored in browser `localStorage` in every mode. A comment may hold sensitive text that then stays on disk in the browser.

## Decision (product owner, 2026-12-06)
Keep Drafts and the Outbox in memory only while sensitive/private mode is on. Otherwise they may be persisted in `localStorage`. See ADR 0052 (Accepted). Consequence: in sensitive mode an offline comment in the Outbox is lost on reload.

## Switch (decided by the product owner, 2026-12-06)
Sensitive mode is the hub-level env var `INTERACTIVE_DOCS_SENSITIVE`, read once at hub start by `storage.py` (default `1` = on, `0` = off; env only). The page gets it as `{{SENSITIVE_MODE}}`, which is `const SENSITIVE_MODE` in `doc.html`. Drafts and the Outbox are memory-only when it is on and `localStorage` when it is off.
Consequence: because the default is ON, `localStorage` persistence happens only when the hub starts with `INTERACTIVE_DOCS_SENSITIVE=0`. This changes today's behaviour (Drafts persist always). The owner may choose another default.

## Acceptance criteria
- [x] The switch is decided (env var `INTERACTIVE_DOCS_SENSITIVE`) and written in ADR 0052 and **Sensitive mode** in CONTEXT.md.
- [x] The code reads `SENSITIVE_MODE` (not a new switch) to choose memory-only or `localStorage`.
- [x] A hub started without the variable (default on) keeps Drafts and the Outbox in memory only; with `INTERACTIVE_DOCS_SENSITIVE=0` they persist.
- [x] With the mode on, Drafts and Outbox entries are not written to `localStorage`; they stay in memory and are not restored after a reload.
- [x] With the mode off, Drafts and Outbox entries are written to and restored from `localStorage` as today.
- [x] A page opened on a hub that runs with the mode on deletes the Drafts and Outbox entries already stored (left from a run with the mode off).

## Test plan
- UI suites need a hub started both ways: once without the variable (or `=1`), once with `INTERACTIVE_DOCS_SENSITIVE=0`. The flag is read at hub start, so each way is a separate hub run.
- UI suite, mode on (hub default): type a Draft, queue an Outbox entry; assert `localStorage` has no Draft or Outbox key; reload; assert nothing is restored.
- UI suite, mode off (hub with `INTERACTIVE_DOCS_SENSITIVE=0`): same steps; assert keys exist and the text is restored after reload.
- UI suite, switch: store a Draft and an Outbox entry on the hub with the mode off, restart the hub with the mode on, open the page, assert both keys are gone.
- Manual: repeat in a real browser and check DevTools Application > Local Storage.

## Notes
- Replaces the decision task `decide-sensitive-mode-for-drafts-and-outbox`.

## Implementation
- `_template/doc.html` (template version 62): `readContentJson()` and `writeContentJson()` use an in-memory `memoryStore` while `SENSITIVE_MODE` is on, and `localStorage` when it is off. Only Drafts and the Outbox use them. `readStoredJson()` and `writeStoredJson()` stay plain `localStorage` and keep backing the change-viewed, auto-open-on-reply and reply-fold preferences. `purgeStoredPersistence()` runs at page load in sensitive mode and removes the Draft and Outbox keys of the doc. No new switch.
- Docs: `agents/ui-inventory.md` updated; `agents/prd.md`, `CONTEXT.md` and ADR 0052 already described the decision.
- Tests: new `tests/ui/test_0052_sensitive_mode_memory_only.py` (mode on by default: nothing written, nothing restored; mode off: written and restored; purge of keys left by a run with the mode off; purge leaves other docs alone). Fixture `sensitive_mode_off` in `tests/ui/conftest.py` makes the hub run with the mode off; `test_0017_persist_drafts.py`, `test_0017_offline_outbox.py` and the two restored-draft tests in `test_sticky_thread_header_and_toc_scroll_spy.py` use it.
- Fail without the fix: with the old `doc.html` the default-mode and purge tests fail; the mode-off tests pass.
- Results: UI files run one at a time, all pass (new 4, persist_drafts 15, offline_outbox 2, sticky 42); backend 306 passed, 1 skipped.
- Screenshots: `tasks/done/sensitive-mode-keeps-drafts-in-memory/` (r1-*.png) from a throwaway hub on port 8221 (mode on and mode off, typed and after reload).
- Known limitations: the hub reads the flag at start; an open page keeps its value. In sensitive mode an Outbox entry is lost on reload (accepted in ADR 0052). Tests flip `storage.SENSITIVE` in the in-process hub instead of starting a hub process with the env var.

### Rework round 1
- Preferences (change-viewed, auto-open, reply fold) back on plain `localStorage`; new UI test checks they survive a reload in sensitive mode while Draft and Outbox stay empty (failed on the previous code).
- Failed-send banner says the message is kept only in this tab, not saved, and is lost on reload, when the mode is on (`UNSENT_NOTE_MEMORY_ONLY`); old text when off (`UNSENT_NOTE_SAVED`). Tested in both modes.
- The Sensitive badge has a tooltip (`SENSITIVE_BADGE_HINT`) saying text is in memory only and is lost on reload, tab close or thread switch.
- Limit: the in-memory store lives in the thread iframe, so a thread switch in the split pane loses the Draft. Follow-up: `tasks/todo/keep-drafts-across-thread-switch-in-sensitive-mode.md`.
- Test selectors stay duplicated with the test_0017 files: `conftest.py` holds fixtures only and no shared constants module exists.

## Review
Outcome: APPROVED by all three reviewers (feature r2, code r3, UI r3). Merged into `upgrade` with template version 62 (v61 was taken by `escape-section-tab-title-and-ids`). Reports: `tasks/done/sensitive-mode-keeps-drafts-in-memory/reviews/`. Screenshots: `tasks/done/sensitive-mode-keeps-drafts-in-memory/`.

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 | CHANGES REQUESTED | APPROVED (non-blocking notes) | CHANGES REQUESTED |
| 2 | APPROVED | CHANGES REQUESTED | CHANGES REQUESTED |
| 3 | - | APPROVED | APPROVED |

Round 1 findings and fixes:
- Feature F1 (medium): change-viewed, auto-open and reply-fold preferences wrongly went to memory. Fixed: they are back on plain `localStorage`; new UI test covers a reload.
- Feature F2-F4 (low): purge covers the opened doc only; ordering note; one flaky persist_drafts run. Accepted.
- UI F1 (high): offline failed-send banner said the text was saved. Fixed: the note says "kept only in this tab" when the mode is on (`UNSENT_NOTE_MEMORY_ONLY`).
- UI F2 (medium): nothing told the user that Drafts are not kept. Fixed in round 2 and 3: tooltip, then a visible line "Sensitive mode: unsent text is not saved." in the thread header.
- UI F3 (medium): Draft lost on thread switch in the split pane. Accepted as follow-up `tasks/todo/keep-drafts-across-thread-switch-in-sensitive-mode.md`.
- Code round 1: duplicated test selectors, env-dependent default test. Non-blocking.

Round 2 findings and fixes:
- Code: `agents/ui-inventory.md` named the wrong helpers and missed the new banner note and badge tooltip. Fixed in rework 2.
- UI F2: `title` tooltip is hover-only (not on touch or keyboard). Fixed with the visible line.

Round 3: all approved. UI N1 (low): in a long thread the visible line scrolls out of view (about 2200 px at 1440, 3100 px at 375). Follow-up: `tasks/todo/show-sensitive-note-in-sticky-thread-bar.md`.

Rework 3 (merge regression): the visible line was a full-width row in the header and pushed `looks-good` to 441 px at 1280x720 (limit 400). It is now an inline `#sensitive-note` span on the title row (single line, truncates, full text in its tooltip), so it takes no extra row. Verified at 375/768/1280/1440 with a long title, no horizontal overflow (screenshots `r3-on-*-note.png`). The sticky-bar follow-up `show-sensitive-note-in-sticky-thread-bar` stays open.
