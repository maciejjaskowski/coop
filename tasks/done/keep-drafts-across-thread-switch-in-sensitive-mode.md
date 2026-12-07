---
ui_principle: No lost content
adr: [0052]
findings: []
severity: medium
---

# Keep Drafts across a thread switch in sensitive mode

## Problem
In sensitive mode the in-memory store of Drafts and the Outbox (`memoryStore` in `doc.html`) lives in the thread iframe. In the split pane a thread switch replaces the iframe, so an unsent Draft is lost when the user opens another thread and comes back. With the mode off the Draft is restored from `localStorage`. Found by the UI review of `sensitive-mode-keeps-drafts-in-memory` (finding F3). The Sensitive badge tooltip states the limit.

## Acceptance criteria
- [x] In sensitive mode a Draft and an Outbox entry survive a thread switch in the split pane, and are still lost on a reload of the whole page.
- [x] Nothing is written to `localStorage` in sensitive mode.
- [x] The badge tooltip no longer says that a thread switch loses the text.

## Notes
- Idea: keep the store in the parent window (the index page), which the doc iframe reaches through `window.parent`, with the iframe own memory as the fallback when the doc is opened alone.
- ADR 0052 amendment may be needed.

## Implementation
- `index.html` owns `window.sensitiveMemoryStore` (a `Map`). `_template/doc.html` (v97) uses it as `memoryStore` through `window.parent` when it runs in the iframe, and falls back to its own `Map` when opened alone. Nothing new goes to `localStorage`.
- The Sensitive badge tooltip (en and pl) no longer mentions a thread switch.
- ADR 0052 amended (Proposed); `agents/architecture.md` and `agents/ui-inventory.md` updated. No API change, so `agents/coop-api.md` is unchanged.
- Tests: `tests/ui/test_0052_sensitive_mode_thread_switch.py` (draft survives, Outbox entry survives, whole-page reload loses the draft, tooltip text).
- Screenshots: `tasks/review/keep-drafts-across-thread-switch-in-sensitive-mode/screenshots/` at 375, 768 and 1440.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (non-blocking findings only). No round 2. Reports in `tasks/done/keep-drafts-across-thread-switch-in-sensitive-mode/reviews/`; the UI reviewer's screenshots (375, 768, 1440; en and pl) in `screenshots-ui/`; the implementer's in `screenshots/`.
Merge: `upgrade` was merged into the branch. Conflicts in `_template/doc.html` (header, history comment, two `sensitive.hint` / `search.placeholder` catalog lines) and `agents/ui-inventory.md` (sensitive-note bullet). The task's v92 was renumbered to v97 (upgrade was at v96); upgrade's v92 to v96 entries kept, the task's entry added as v97. Catalog: the task's shorter `sensitive.hint` (no thread-switch loss) with upgrade's short `search.placeholder`. The template header reads v97.
Non-blocking follow-ups: `mark-0052-thread-switch-amendment-proposed-in-adr-header-and-architecture`, `test-sensitive-store-cross-origin-fallback-and-thread-isolation`, `tidy-sensitive-store-helpers`.
