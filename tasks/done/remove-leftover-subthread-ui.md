---
ui_principle: Compression
adr: []
findings: [B-10]
severity: low
---

# Remove leftover subthread and nested item UI

## Problem
Nested items and "Start a new sub-thread" links still show on the thread page, although the PRD (section 4.2.1) and CONTEXT.md say Item, Subthread and Tab were removed in the rework. They add clutter and a path the product no longer supports.

## Evidence
- B-10: tasks/review_ui/screenshots/b-thread-full-1440.png

## Acceptance criteria
- [ ] No "Start a new sub-thread" control and no nested item rendering in doc.html.
- [ ] A section with no nested items looks the same as before.
- [ ] Existing state.json files that still hold nested items load without error (decide with the product owner: hide, flatten, or migrate).
- [ ] Contents list shows sections only.

## Test plan
- UI suite: Playwright loads a thread and asserts that no element with sub-thread text exists.
- Backend: loading an old state.json with nested items does not fail (real tmp file, pydantic validation).

## Notes
- Decision for the product owner: what happens to existing nested items in old docs.
- Also removes the breadcrumb need in sticky-thread-header-and-toc-scroll-spy.
- agents/ui-inventory.md describes the retired behavior; no ADR change expected, but check ADR 0030 (agent-initiated section and item creation) for item text.

## Implementation
- Changed `_template/doc.html` (version 46 -> 47): removed `newSubthreadForm`, `submitNewSubthread`, `openSubthreadFor`, the "reply as subthread" link in `bubble()`, `itemHtml`, `spawnedFromBadge`, subthread form-state preservation; `walkTarget` no longer descends into `items`, so purge of pending comments and Contents roll-up (unread, last reply) cover sections/panes only. Contents list already listed sections only.
- `SKILL.md` step 3 no longer mentions the browser sub-thread control. Backend `POST /api/item` kept (ADR 0030, agent-initiated; not in scope).
- Tests: `tests/test_tolerant_parsing.py` (legacy nested items load and stay in `state.json` byte-for-byte semantics), `tests/test_doc_html_template_copy.py` (template has no sub-thread/itemHtml). Full suite: 223 passed.
- Product-owner decision taken: old nested items are hidden, not flattened or migrated. Data stays in `state.json` untouched (safest, reversible, no data loss). Their replies are no longer visible in the UI or counted for unread in Contents.
- Not changed: `agents/ui-inventory.md` (describes retired behavior, marked "not carried forward"); no ADR change.
- Verified in Chrome on own hub (port 8207, throwaway data with nested items): before shows sub-thread text and nested item; after shows neither, section looks unchanged. Screenshots: `tasks/review/remove-leftover-subthread-ui/before-thread-1440.png`, `after-thread-1440.png`.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 870a7f4.

### Follow-ups

- None.
