---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Encode the slug in the doc list frame src and prompt

## Problem
Follow-up from the reviews of `escape-titles-in-doc-list-and-archive`. In `index.html` the `frame.src` (~line 168) and the `prompt()` text (~line 296) use the slug without `encodeURIComponent`. Not exploitable (slugs come from the server, `frame.src` is not HTML), but it differs from the `href`, which is encoded.

## Acceptance criteria
- [ ] `frame.src` builds its path with `encodeURIComponent(slug)`.
- [ ] The `prompt()` text uses the group value consistently with the rest of the page.
- [ ] Doc list behaviour is unchanged for normal slugs.

## Test plan
- UI suite: open a doc from `/` and assert the frame `src` is the encoded path and the doc loads.

## Implementation
- `index.html`: `frame.src` now uses `encodeURIComponent(slug)`.
- `agents/ui-inventory.md`: notes that the frame `src` is URL-encoded.
- The `prompt()` text already uses the group value as plain text (the server slugifies group names, and `prompt()` is not HTML). No change needed.
- Tests: new `tests/ui/test_0051_slug_in_doc_list_frame_src.py` (frame `src` for slug `a b/c?x=1#y`; add-thread prompt text). Seen failing first. Backend suite: 359 passed, 1 skipped. UI file: 2 passed.
- Screenshot: `screenshots/doc-list-encoded-frame-src.png`.
- Template version: not changed (`index.html` is not the doc template).
- Limitation: slugs are server-generated, so the test mocks `GET /api/docs` to return a hostile slug.

## Review
Round 1 (commit 160a1ce): feature APPROVED, code APPROVED, UI APPROVED. No findings to fix. Reports in `tasks/done/encode-slug-in-doc-list-frame-src-and-prompt/reviews/`.
Evidence: new `tests/ui/test_0051_slug_in_doc_list_frame_src.py` 2 passed; mutation (encodeURIComponent removed) fails `test_frame_src_uses_the_encoded_slug`; backend 359 passed. UI review in a real browser at 1440/1280/768/375: hostile slug stays one path segment, nothing executes, group prompt text is plain. Screenshots in `tasks/done/encode-slug-in-doc-list-frame-src-and-prompt/screenshots/`.
Follow-ups: pre-existing landing page horizontal scroll at 375 px (442 px wide) is already tracked as `fix-landing-page-horizontal-scroll-at-375`.
