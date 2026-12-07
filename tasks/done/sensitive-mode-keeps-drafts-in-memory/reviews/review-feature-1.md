# Feature review, round 1: sensitive-mode-keeps-drafts-in-memory

Commit 95e3a6c. Reviewer: feature. Verdict: **CHANGES REQUESTED**

## Acceptance criteria
1. Switch decided and written in ADR 0052 and CONTEXT.md: PASS (ADR amendment, CONTEXT.md "Sensitive mode", prd.md, ui-inventory.md).
2. Code reads `SENSITIVE_MODE`, no new switch: PASS (`doc.html` line 3796; `storage.py` line 168 reads the env var once).
3. Default hub = memory only; `INTERACTIVE_DOCS_SENSITIVE=0` = persist: PASS (live check below).
4. Mode on: nothing written, nothing restored: PASS for Drafts and Outbox.
5. Mode off: written and restored: PASS.
6. Page on a mode-on hub deletes stored Draft and Outbox of that doc: PASS (`purgeStoredPersistence`, test_mode_on_deletes_...).

## Live check (Chrome, Playwright, throwaway hubs 8261 default and 8262 `=0`, temp data dirs, stopped by PID)
- 8261 (default): `SENSITIVE_MODE` true. Typed Draft "SECRET DRAFT" and queued failed Outbox "SECRET OUTBOX". localStorage held only `interactive-doc-collapse:rv`. No secret in localStorage, sessionStorage (empty), cookie (empty), IndexedDB (0 DBs). After reload: Draft empty, 0 failed bubbles.
- 8262 (`=0`): localStorage held `interactive-docs-draft:rv`, `interactive-docs-outbox:rv` with the secret text, plus `interactive-doc-change-viewed:rv`. After reload: Draft restored, 1 failed bubble.
- No page errors from the template (only 404/ERR_FAILED resource noise, same in both).

## Tests
- New UI file: 4 passed.
- test_0017_persist_drafts: first run 1 failed, 14 passed (flaky; not analysed); re-run 15 passed.
- test_0017_offline_outbox: 2 passed.
- test_sticky_thread_header_and_toc_scroll_spy: 42 passed.
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 306 passed, 1 skipped.

## localStorage audit (rg localStorage|sessionStorage|indexedDB|document.cookie)
`doc.html` writes: TOC collapsed flag, UI language, section collapse state (`COLLAPSE_KEY`), column layout widths, plus `readStoredJson/writeStoredJson` users. No user-typed content (comments, notes, search text, tag input) goes to any storage other than Drafts and Outbox. No sessionStorage, IndexedDB or cookie use in `doc.html`. `index.html` stores only scroll position per slug and `leftPaneCollapsed`. No leak of typed content found.

## Findings
1. **Regression (medium): `readStoredJson/writeStoredJson` are NOT only used by Drafts and Outbox.** The implementation note says they are. They also back `CHANGE_VIEWED_KEY` (`interactive-doc-change-viewed:<slug>`, line 1700/1708), `AUTO_OPEN_ON_REPLY_KEY` (line 2577/2680) and `REPLY_FOLD_KEY` (line 2654/2665). With the mode on (the default) these three non-content preferences are now memory only. Verified live: on 8261 the change-viewed key never appears in localStorage; on 8262 it does. Effect: every reload is a "first visit" for the Changes baseline (`viewedChangeMap === null`), so the "updated since you last looked" state is lost; the auto-open-on-reply checkbox and folded replies reset on reload. ADR 0052 and the task scope only Drafts and the Outbox. Fix: give Drafts/Outbox their own memory-aware read/write (or pass a flag), and keep the other three on plain `localStorage`. Add a test: mode on, toggle auto-open / fold a reply, reload, state survives.
2. **Low: purge scope is the opened doc only.** `purgeStoredPersistence` removes the keys of the current doc. Drafts and Outbox of other docs left by a mode-off run stay on disk until each doc is opened (the test "leaves other docs alone" pins this). This matches the acceptance wording ("entries already stored", per page) and I do not require a change. Judgement: removing only this doc's keys is correct and safe (it must not touch `interactive-doc-collapse:*`, layout, etc.). If the owner wants a full wipe, a prefix sweep over `DRAFTS_CONFIG.storage_key_prefix` and `OUTBOX_CONFIG.storage_key_prefix` is a follow-up task; note it in the ADR as a known limitation.
3. **Low (informational): ordering.** `loadViewedChangeMap()` runs at line ~1710, before `const SENSITIVE_MODE` (line 3796) and `memoryStore` (line ~3865) are initialised. The TDZ `ReferenceError` is swallowed by the try/catch in `readStoredJson`, so it returns the fallback and no page error appears. This works by accident; finding 1's fix removes the dependency for that key.
4. **Low: flaky test.** `test_0017_persist_drafts.py` failed once in a full-file run (1 of 15), passed on re-run. Not shown to be caused by this change; the implementer should look if it recurs.
5. Note only: template v61 also exists on another unmerged branch; collision is handled at merge.

## Verdict
CHANGES REQUESTED: fix finding 1 (restrict memory-only storage to Drafts and the Outbox, add a test). Findings 2 to 4 are optional.
