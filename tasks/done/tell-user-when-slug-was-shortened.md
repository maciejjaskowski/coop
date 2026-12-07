---
ui_principle: No surprises
adr: []
findings: []
severity: low
---

# Tell the user when a slug was shortened

## Problem
Follow-up from `handle-overlong-slug-on-doc-creation`. The server now truncates a slug longer than `slug.max_length`. Nothing tells the user that the slug differs from the title.

## Acceptance criteria
- [ ] After creating a doc with a long title, the user sees that the slug was shortened.
- [ ] A title that fits the limit shows no notice.

## Test plan
- Backend: the `POST /api/docs` response states that the slug was shortened.
- UI: create a doc with a 300-character title; the notice shows.

## Implementation
- `storage.slug_is_shortened(title)` is true when the full slug is longer than `slug.max_length`. `slugify` now shares `_full_slug` with it.
- `POST /api/docs` returns `slug_shortened` next to `slug`. A dedupe suffix does not set it.
- Hub landing page (`index.html`): `#new-doc-notice` shows "The title is long, so the address was shortened to /<slug>/." after creation. It hides when the next created title fits.
- `agents/coop-api.md` documents the field.
- Tests: `tests/test_overlong_slug.py` (4 new backend tests), `tests/ui/test_tell_user_when_slug_was_shortened.py` (notice shows for a 300-character title; no notice for a short one).
- Screenshots: `screenshots/slug-shortened-375.png`, `slug-shortened-1440.png`.
- Known limitation: a shortened group name gets no notice (out of scope).

### Rework round 1
- Notice hides at the start of each submit; `role="status"` and `break-all` added.
- New UI tests: hides on next fitting title, status role, no overflow at 375 px for a single-word slug. Mutation-checked (removing `break-all`, `role`, or both hide paths fails a test).
- `agents/ui-inventory.md` section 1.5 documents `#new-doc-notice` and `showSlugNotice`.
- Screenshots refreshed (375: single-word title; 1440: multi-word title).


## Review
Round 1: CHANGES REQUESTED. Round 2 (rework c7c1475): code APPROVED, UI APPROVED, feature CHANGES REQUESTED (submit-time hide had no guard test). Round 3 (commit 7886ad6): feature APPROVED, no findings. Reports in `tasks/done/tell-user-when-slug-was-shortened/reviews/`.
Evidence: backend 353 passed, 1 skipped; UI `tests/ui/test_tell_user_when_slug_was_shortened.py` 5 passed (6 with the failed-create guard test); mutations (remove `break-all`, `role="status"`, either hide path) each fail a test; notice does not overflow at 375, 768 and 1440 px; contrast about 4.9:1. Screenshots in `tasks/done/tell-user-when-slug-was-shortened/screenshots/`.
Known limitation: a shortened group name gets no notice (out of scope).
